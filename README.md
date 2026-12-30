# Spirit

A KDE desktop style by **Zen-Den**, inspired by the light and colors of Omnis. It brings cream lettering, soft ink-slate shading and gold underlines to Kvantum, Plasma 6 and KWin window decorations, with a matching KDE color scheme and sunrise launcher icon.

## Install

From the repository root or the extracted Spirit package, run these commands in Bash. They install Spirit for your account and replace any existing files of the same name.

```bash
config="${XDG_CONFIG_HOME:-$HOME/.config}"
data="${XDG_DATA_HOME:-$HOME/.local/share}"
mkdir -p "$config/Kvantum" "$data/plasma/desktoptheme" "$data/color-schemes" "$data/icons/hicolor/scalable/apps"
mkdir -p "$data/aurorae/themes" "$data/wallpapers" "$data/plasma/look-and-feel"
cp -R look-and-feel/org.zenden.spirit "$data/plasma/look-and-feel/"
cp -R wallpapers/Spirit "$data/wallpapers/"
cp -R aurorae/Spirit "$data/aurorae/themes/"
cp -R kvantum/Spirit "$config/Kvantum/"
cp kvantum/Spirit/Spirit.colors "$data/color-schemes/"
cp -R plasma/Spirit "$data/plasma/desktoptheme/"
cp icons/spirit-sunrise.svg "$data/icons/hicolor/scalable/apps/"
```

Choose Kvantum as the application style in KDE System Settings. To activate the widget, color and Plasma themes, run

```bash
kvantummanager --set Spirit
plasma-apply-colorscheme Spirit
plasma-apply-desktoptheme Spirit
```

KWin's Aurorae window decoration is installed separately from the active selection. To use it, open **System Settings → Colors & Themes → Window Decorations**, select **Spirit** and click **Apply**. KWin keeps your existing title-bar button layout. Applications that draw their own title bars may look different.

For the optional sunrise icon, right-click the application launcher, open its configuration and choose **spirit-sunrise**. Your wallpaper, fonts, other application icons and panel layout stay under your control. Reopen apps that cache their style. Some applications draw their own controls.

## Plasma startup splash

In **System Settings → Colors & Themes → Splash Screen**, select **Spirit** and click **Apply**. This controls the transition from login to the Plasma desktop. The gold sun rises over the lake and five dots light up as Plasma starts. The splash follows Plasma's animation speed setting.

To preview it without logging out, run `ksplashqml --test --window --nofork org.zenden.spirit`. To restore the previous splash, select it again in the same settings page.

## Lock screen and login

Spirit uses one twilight landscape for both screens. On Plasma 6.8, open **System Settings → Screen Locking → Configure Appearance** and choose **Spirit** as the image. Plasma supplies the clock, unlock prompt and password handling. The image also works as a desktop wallpaper. The lock screen selection is independent of your desktop wallpaper and automatic locking settings.

For the login screen, Spirit includes a Qt 6 SDDM theme for KDE Plasma. It uses the Plasma keyboard indicator and prefers Iosevka Charon when the font is installed system-wide. Preview it with a sample username and leave the password blank.

```bash
sddm-greeter-qt6 --test-mode --theme "$PWD/sddm/Spirit"
```

The account-level install above leaves the system login screen alone. To install the login theme for all users, open **System Settings → Login Screen (SDDM)** and use **⋮ → Install From File** with `packages/Spirit-SDDM.tar.gz`. If using the extracted complete ZIP, create this archive with `tar -czf Spirit-SDDM.tar.gz -C sddm Spirit`. Installing requires administrator authorization. Select **Spirit** and apply when ready. To switch back, choose the previous login theme and lock wallpaper in their respective settings.

## Appearance

Controls use a 4 px corner radius, menus use 6 px and larger surfaces use 8 px. The rounded corners on floating panels follow their blur masks. KWin draws the title bar, while applications control the lower corners of their windows. Full-screen artwork stays edge to edge.

The panel fades toward its edges. Gold marks the active task, while a softer line identifies other running tasks. Kickoff, calendar, menus and tooltips use denser shading than windows. The compositor supplies blur where available. The style includes opaque fallbacks.

Tabs, fields, views, buttons and toolbars use underlines. A thicker line and bold label mark the default action when the application defines one.

Floating windows have rounded top corners. The title bar blends into the Kvantum window body without a divider. A small gold mark inside the title bar indicates focus. Inactive controls dim. Hovering highlights the controls in gold or the close button in coral. Maximized windows use a compact title bar with square corners.

## Obsidian

Spirit uses a single solid Midnight background (`#060D10`) across the editor, tabs and sidebars in desktop dark mode. Thin gold underlines mark tags, active tabs, selected files and active sidebar icons. Hovering over a tab, file, folder or sidebar icon gives it the same underline without a background fill. Light mode keeps Obsidian’s defaults.

Extract `packages/Spirit-Obsidian.zip` into your vault’s `.obsidian/themes/` directory, or copy the entire `obsidian/Spirit` folder there. Check that `.obsidian/themes/Spirit/theme.css` and `manifest.json` sit together. Reopen the vault and select **Settings → Appearance → Base color scheme → Dark**, then choose **Spirit** under **Themes**. To switch back, select your previous theme.

[Reading view](previews/obsidian.png) · [Live Preview](previews/obsidian-editor.png)

## Build and check

```bash
python3 -B tools/build.py
python3 -B tools/checks.py
```

The build uses Python 3 to rebuild Spirit and write `packages/Spirit.zip`. Plasma and Aurorae metadata, plasmarc and the sunrise icon are maintained directly. Checks use PyQt6 with Qt SVG to validate the assets, window frames, button states and palette names and to calculate Spirit text contrast. The repository's `previews/` directory contains captures from an isolated test desktop. The ZIP includes the splash and SDDM thumbnails. Settings backups and the separate preview gallery stay outside it. The build also creates standalone splash, window decoration and SDDM archives.

To switch back, select your previous Kvantum theme, color scheme, Plasma style and window decoration. Reset the launcher icon in its configuration if you changed it.
