using Foundation;

namespace MapboxCoreMaps;

public partial class MBMMapOptions
{
    public MBMMapOptions(NSNumber? contextMode, NSNumber? constrainMode, NSNumber? viewportMode,
        NSNumber? orientation, NSNumber? crossSourceCollisions, MBMSize? size,
        MBMGlyphsRasterizationOptions? glyphsRasterizationOptions)
        : this(contextMode, constrainMode, viewportMode, orientation, crossSourceCollisions,
            size, glyphsRasterizationOptions, null)
    {
    }

    public MBMMapOptions(NSNumber? contextMode, NSNumber? constrainMode, NSNumber? viewportMode,
        NSNumber? orientation, NSNumber? crossSourceCollisions, MBMSize? size, float pixelRatio,
        MBMGlyphsRasterizationOptions? glyphsRasterizationOptions)
        : this(contextMode, constrainMode, viewportMode, orientation, crossSourceCollisions,
            size, pixelRatio, glyphsRasterizationOptions, 1, null)
    {
    }
}
