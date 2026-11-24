#!/usr/bin/env python3
"""Rebuild the Objective-C bridge against the pinned Mapbox SDK."""

import argparse
import base64
import hashlib
import os
from pathlib import Path
import plistlib
import shutil
import subprocess
import tarfile
import urllib.request
import zipfile


VERSION = "11.35.2"
SOURCE_COMMIT = "3f76bfb0f627d9fd0376e67d34bd8675fbd61173"
SDK_SHA256 = "ea67f293a625ef7f4d8725b2c96717ac8aa44778b3d2d62bb192a6eb6bb81d5f"
HERE = Path(__file__).resolve().parent
NAME = "MapboxMapObjC"


def download(url, destination, token=None):
    if destination.exists():
        return destination
    request = urllib.request.Request(url)
    if token:
        encoded = base64.b64encode(f"mapbox:{token}".encode()).decode()
        request.add_header("Authorization", f"Basic {encoded}")
    temporary = destination.with_suffix(".download")
    with urllib.request.urlopen(request) as response, temporary.open("wb") as output:
        shutil.copyfileobj(response, output)
    temporary.replace(destination)
    return destination


def compile_framework(source, native, build, sdk, arch):
    variant = "ios-arm64" if sdk == "iphoneos" else "ios-arm64_x86_64-simulator"
    suffix = "" if sdk == "iphoneos" else "-simulator"
    target = f"{arch}-apple-ios15.0{suffix}"
    output = build / f"{sdk}-{arch}" / f"{NAME}.framework"
    headers = output / "Headers"
    modules = output / "Modules" / f"{NAME}.swiftmodule"
    headers.mkdir(parents=True, exist_ok=True)
    modules.mkdir(parents=True, exist_ok=True)
    sdk_path = subprocess.check_output(["xcrun", "--sdk", sdk, "--show-sdk-path"], text=True).strip()
    command = ["xcrun", "--sdk", sdk, "swiftc", "-module-name", NAME,
               "-emit-library", "-emit-module", "-enable-library-evolution", "-swift-version", "5",
               "-target", target, "-sdk", sdk_path, "-O", "-whole-module-optimization",
               "-module-cache-path", str(build / "module-cache"),
               "-emit-module-path", str(modules / f"{arch}.swiftmodule"),
               "-emit-module-interface-path", str(modules / f"{arch}.swiftinterface"),
               "-emit-objc-header-path", str(headers / f"{NAME}-Swift.h"),
               "-Xlinker", "-install_name", "-Xlinker", f"@rpath/{NAME}.framework/{NAME}",
               "-o", str(output / NAME)]
    for framework in ["MapboxMaps", "MapboxCoreMaps", "MapboxCommon", "Turf"]:
        command += ["-F", str(native / f"{framework}.xcframework" / variant), "-framework", framework]
    command += [str(path) for path in sorted(source.rglob("*.swift"))]
    subprocess.run(command, check=True)
    with (output / "Info.plist").open("wb") as stream:
        plistlib.dump({"CFBundleExecutable": NAME, "CFBundleIdentifier": f"com.mapbox.dotnet.{NAME}",
                       "CFBundleName": NAME, "CFBundlePackageType": "FMWK",
                       "CFBundleShortVersionString": VERSION, "CFBundleVersion": VERSION,
                       "MinimumOSVersion": "15.0",
                       "CFBundleSupportedPlatforms": ["iPhoneOS" if sdk == "iphoneos" else "iPhoneSimulator"]}, stream)
    (headers / f"{NAME}.h").write_text(f"#import <Foundation/Foundation.h>\n#import <{NAME}/{NAME}-Swift.h>\n")
    (output / "Modules/module.modulemap").write_text(
        f'framework module {NAME} {{\n  umbrella header "{NAME}.h"\n  export *\n  module * {{ export * }}\n}}\n')
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sdk-archive", type=Path, help="Use an already downloaded MapboxMaps SDK ZIP")
    parser.add_argument("--source-archive", type=Path, help="Use the pinned upstream bridge source tarball")
    args = parser.parse_args()
    build = HERE / "build"
    build.mkdir(exist_ok=True)
    source_archive = args.source_archive or download(
        f"https://api.github.com/repos/tuyen-vuduc/mapbox-ios-objective-c/tarball/{SOURCE_COMMIT}",
        build / "bridge-source.tar.gz")
    sdk_archive = args.sdk_archive
    if sdk_archive is None:
        token = os.environ.get("MAPBOX_DOWNLOADS_TOKEN")
        if not token:
            parser.error("Set MAPBOX_DOWNLOADS_TOKEN or pass --sdk-archive")
        sdk_archive = download(
            f"https://api.mapbox.com/downloads/v2/mobile-maps-ios/releases/ios/{VERSION}/MapboxMaps.zip",
            build / f"MapboxMaps-{VERSION}.zip", token)
    if hashlib.sha256(sdk_archive.read_bytes()).hexdigest() != SDK_SHA256:
        raise ValueError("The Mapbox SDK archive does not match the pinned SHA-256")
    source = build / "source"
    if source.exists():
        shutil.rmtree(source)
    source.mkdir()
    with tarfile.open(source_archive) as archive:
        archive.extractall(source, filter="data")
    source = next(source.glob("*/MapboxMapObjC"))
    subprocess.run(["patch", "-p1", "-i", str(HERE / f"mapbox-{VERSION}.patch")], cwd=source, check=True)
    with zipfile.ZipFile(sdk_archive) as archive:
        archive.extractall(build / "native")
    native = build / "native/artifacts"
    device = compile_framework(source, native, build, "iphoneos", "arm64")
    simulator = compile_framework(source, native, build, "iphonesimulator", "arm64")
    intel = compile_framework(source, native, build, "iphonesimulator", "x86_64")
    subprocess.run(["xcrun", "lipo", "-create", str(simulator / NAME), str(intel / NAME),
                    "-output", str(simulator / NAME)], check=True)
    shutil.copytree(intel / "Modules" / f"{NAME}.swiftmodule", simulator / "Modules" / f"{NAME}.swiftmodule", dirs_exist_ok=True)
    arm_header = (simulator / "Headers" / f"{NAME}-Swift.h").read_text()
    intel_header = (intel / "Headers" / f"{NAME}-Swift.h").read_text()
    (simulator / "Headers" / f"{NAME}-Swift.h").write_text(
        f"#if defined(__arm64__)\n{arm_header}\n#elif defined(__x86_64__)\n{intel_header}\n#endif\n")
    framework = build / f"{NAME}.xcframework"
    if framework.exists():
        shutil.rmtree(framework)
    subprocess.run(["xcodebuild", "-create-xcframework", "-framework", str(device),
                    "-framework", str(simulator), "-output", str(framework)], check=True)
    shutil.copy2(HERE / "LICENSE", framework / "LICENSE")
    artifact = HERE.parent / "artifacts" / f"MapboxMapsObjC-{VERSION}"
    shutil.make_archive(str(artifact), "zip", build, framework.name)
    shutil.copytree(device / "Headers", HERE.parent / "artifacts" / f"{NAME}.xcframework" /
                    "ios-arm64" / f"{NAME}.framework" / "Headers", dirs_exist_ok=True)
    print(f"Built {artifact}.zip")


if __name__ == "__main__":
    main()
