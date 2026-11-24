# Test Harnesses

This folder contains three minimal integration apps for validating the imported
Mapbox bindings:

- `MapboxBindings.AndroidHarness`: native .NET Android harness
- `MapboxBindings.iOSHarness`: native .NET iOS harness
- `MapboxBindings.MauiHarness`: .NET MAUI harness targeting Android and iOS

Open `MapboxBindings.TestHarnesses.sln` to work with all three from one
solution.

## Required Tokens

- `MAPBOX_DOWNLOADS_TOKEN`: required for Mapbox native downloads. Android also
  accepts it through Gradle properties, for example
  `~/.gradle/gradle.properties`; iOS package targets read it directly as an
  environment/MSBuild property.
- `MAPBOX_TESTHARNESS_TOKEN`: public Mapbox access token used by the native
  Android, iOS, and MAUI test harnesses. Native Android writes it to a generated
  string resource; native iOS writes it to generated `MBXAccessToken` app
  manifest metadata. MAUI embeds it in harness assembly metadata.
- `MAPBOX_ACCESS_TOKEN`: optional runtime override for the Android and MAUI map
  views.
- `MapboxAccessToken`: optional MSBuild property override used by the native iOS and MAUI harnesses
  when you do not want to read `MAPBOX_TESTHARNESS_TOKEN` from the environment.

## Validation Script

Run the repo-local validation flow with:

```bash
./test/validate.sh
```

That script repacks the Android and iOS bindings into the local `nugets`
folders and builds all four harness targets in Release. Pass `Debug` to validate
that configuration. It uses a separate `test/.packages` cache and refreshes only
the local Mapbox packages.
Use a real `MAPBOX_DOWNLOADS_TOKEN` environment variable for clean iOS harness
builds; a Gradle-only token is enough for Android resolution but not for iOS
native package downloads.

## Build Commands

```bash
dotnet pack android/bindings.g.sln -c Debug -p:PackageOutputPath=/absolute/path/to/mapbox-for-dotnet/android/nugets
dotnet pack ios/mapbox-ios.sln -c Debug -p:PackageOutputPath=/absolute/path/to/mapbox-for-dotnet/ios/nugets
dotnet build test/MapboxBindings.AndroidHarness/MapboxBindings.AndroidHarness.csproj -f net11.0-android
dotnet build test/MapboxBindings.iOSHarness/MapboxBindings.iOSHarness.csproj -f net11.0-ios -p:RuntimeIdentifier=iossimulator-arm64 -p:CodesignKey= -p:CodesignProvision=
dotnet build test/MapboxBindings.MauiHarness/MapboxBindings.MauiHarness.csproj -f net11.0-android
dotnet build test/MapboxBindings.MauiHarness/MapboxBindings.MauiHarness.csproj -f net11.0-ios -p:RuntimeIdentifier=iossimulator-arm64 -p:CodesignKey= -p:CodesignProvision=
```

## Running Android Debug Builds

Deploy Debug builds through the SDK's `Install` or `Run` target so fast-deployed
runtime assemblies reach the device. For example, with one emulator connected:

```bash
dotnet build test/MapboxBindings.AndroidHarness/MapboxBindings.AndroidHarness.csproj \
  -c Debug -f net11.0-android -t:Install
```

When multiple devices are connected, pass `-p:AdbTarget="-s DEVICE_SERIAL"`.
Release APKs include their runtime assemblies and can be installed directly.
