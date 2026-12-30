import icon from "../assets/icloud-sync-mark.png";
import icon2x from "../assets/icloud-sync-mark@2x.png";
import icon3x from "../assets/icloud-sync-mark@3x.png";

/**
 * iCloud Sync's icon, the same drawing the dock and launcher show, so the first screen someone
 * sees is the app they will find later. Drawn from the icon master (branding/icons) at exactly
 * the size it is shown, once per screen density: scaled down by the engine instead, a large
 * picture came out soft, like a pasted screenshot.
 */
export function Mark({ className }: { className?: string }) {
  return (
    <img
      className={className}
      src={icon}
      srcSet={`${icon} 1x, ${icon2x} 2x, ${icon3x} 3x`}
      width={100}
      height={100}
      alt=""
      aria-hidden="true"
      draggable={false}
    />
  );
}
