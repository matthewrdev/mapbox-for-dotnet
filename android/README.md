# Mapbox Maps for .NET Android

`Bindings.Mapbox.Maps.AndroidNdk27` includes Mapbox Maps, Common, GeoJSON,
style extensions and plugins in one .NET 11 Android assembly.

## Use in an app

Add the package to your Android application. For a multi-target MAUI app,
keep this reference in the Android item group.

```xml
<PackageReference Include="Bindings.Mapbox.Maps.AndroidNdk27" Version="11.35.2.2" />
```

**Upgrading from the split packages** Remove direct references to the old
Mapbox component packages and rebuild any libraries that used them. Their
types now live in the root assembly. Remove the old Mapbox
`GradleRepository` block if it was only used for these bindings.

Set a secret Mapbox token with download access in `MAPBOX_DOWNLOADS_TOKEN`,
`ORG_GRADLE_PROJECT_MAPBOX_DOWNLOADS_TOKEN`, or the `MAPBOX_DOWNLOADS_TOKEN`
property in `~/.gradle/gradle.properties`. The first build downloads the
native libraries using the bundled Gradle wrapper. Keep the secret out of
your app and source control.

Set your **public** Mapbox token before creating a map.

```csharp
Com.Mapbox.Common.MapboxOptions.AccessToken = "pk...";
```

## Build from source

Use the SDK and workloads pinned in the repository's `global.json`, JDK 21
and Android SDK platform 37.0. From the repository root, run

```bash
dotnet pack android/Mapbox.Android.csproj -c Release -o android/nugets
```

The project and consuming applications share `Mapbox.Android.targets`.
Gradle resolves the Maps SDK and its native dependencies into each build's
intermediate directory. NuGet supplies the other Android dependencies.

To upgrade the SDK, change `_MapboxSdkVersion` in `Mapbox.Android.targets`,
set the package revision in `Mapbox.Android.csproj` and update both Android
harness references. Keep binding metadata fixes in `Transforms/` and C#
helpers in `Additions/`. Run `./test/validate.sh` to test the local packages.

## Attribution

The bindings build on [Tuyen Vu Duc's work](https://github.com/tuyen-vuduc/dotnet-binding-utils).
The binding license is included in `LICENSE`. Native Mapbox components
remain subject to Mapbox's terms.
