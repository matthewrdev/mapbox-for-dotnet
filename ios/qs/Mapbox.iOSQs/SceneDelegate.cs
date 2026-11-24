using System.Diagnostics.CodeAnalysis;
using Foundation;
using UIKit;

namespace Mapbox.iOSQs;

[SuppressMessage("Naming", "CA1711:Identifiers should not have incorrect suffix", Justification = "UIKit uses Delegate for lifecycle classes.")]
[Register("SceneDelegate")]
public class SceneDelegate : UIResponder, IUIWindowSceneDelegate
{
    [Export("window")]
    public UIWindow Window { get; set; }
}
