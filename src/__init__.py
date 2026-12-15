from calibre.customize import Plugin

PLUGIN_NAME = 'Kindle Unicode Filenames'


def apply_patch():
    """Make the Kindle USB driver keep non-ASCII characters in file names."""
    from calibre.devices.kindle.driver import KINDLE

    current = KINDLE.sanitize_callback
    if getattr(current, '_kun_patched', False):
        return
    orig = current

    def sanitize_callback(self, path):
        try:
            from calibre import sanitize_file_name
            from calibre.customize.ui import find_plugin, is_disabled

            plugin = find_plugin(PLUGIN_NAME)
            if plugin is not None and is_disabled(plugin):
                return orig(self, path)
            return sanitize_file_name(path)
        except Exception:
            # A failure here must never break sending a book.
            return orig(self, path)

    sanitize_callback._kun_patched = True
    sanitize_callback._kun_orig = orig
    KINDLE.sanitize_callback = sanitize_callback


class KindleUnicodeNames(Plugin):
    name = PLUGIN_NAME
    description = '傳書到 Kindle 時保留中文等非英文字元的檔名，不轉成拼音。'
    supported_platforms = ['windows', 'osx', 'linux']
    author = 'dave'
    version = (1, 0, 0)
    minimum_calibre_version = (9, 0, 0)

    def initialize(self):
        Plugin.initialize(self)
        apply_patch()
