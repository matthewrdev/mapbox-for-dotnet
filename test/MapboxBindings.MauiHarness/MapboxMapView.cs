using System.Reflection;

namespace MapboxBindings.MauiHarness;

public sealed class MapboxMapView : View
{
    internal static string ResolveAccessToken() =>
        Environment.GetEnvironmentVariable("MAPBOX_ACCESS_TOKEN")
        ?? typeof(MapboxMapView).Assembly.GetCustomAttributes<AssemblyMetadataAttribute>()
            .FirstOrDefault(attribute => attribute.Key == "MapboxAccessToken")?.Value
        ?? throw new InvalidOperationException("Set MAPBOX_TESTHARNESS_TOKEN before building the harness.");
}
