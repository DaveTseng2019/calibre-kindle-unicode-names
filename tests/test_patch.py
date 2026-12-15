"""Run with: calibre-debug.exe tests\\test_patch.py

Uses a temp folder only. Does not touch any device or Calibre setting.
"""
import os
import re
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
ZIP_PATH = os.path.join(ROOT, 'dist', 'kindle_unicode_names.zip')
BAD = set('<>:"|?*') | {chr(i) for i in range(32)}

results = []


def check(label, cond, detail=''):
    results.append((label, bool(cond)))
    print('%s  %s  %s' % ('PASS' if cond else 'FAIL', label, detail))


def has_cjk(s):
    return re.search('[一-鿿]', s) is not None


def make_path(dev, title, authors, fname='book.epub'):
    from calibre.ebooks.metadata.book.base import Metadata
    mi = Metadata(title, authors)
    base = tempfile.mkdtemp(prefix='kun_test_')
    return base, dev.create_upload_path(base, mi, fname, create_dirs=False)


def rel_parts(base, path):
    return os.path.relpath(path, os.path.abspath(base)).split(os.sep)


def main():
    from calibre.devices.kindle.driver import KINDLE, KINDLE2

    dev = KINDLE2(None)

    # Case A: before patch -> pinyin / ASCII only
    check('A0 not patched yet', not getattr(KINDLE.sanitize_callback, '_kun_patched', False))
    base, p = make_path(dev, '三體', ['劉慈欣'])
    print('A path:', p)
    check('A before patch: no CJK in path', not has_cjk(os.path.relpath(p, os.path.abspath(base))))

    # Load the zip with Calibre's own loader (proves the zip is a valid plugin).
    loaded_via = None
    try:
        from calibre.customize import PluginInstallationType
        from calibre.customize.ui import initialize_plugin, load_plugin
        cls = load_plugin(ZIP_PATH)  # returns the plugin class
        check('zip loads via load_plugin', cls.name == 'Kindle Unicode Filenames')
        # initialize_plugin() is what Calibre calls at startup; it runs initialize().
        inst = initialize_plugin(cls, ZIP_PATH, PluginInstallationType.EXTERNAL)
        loaded_via = 'zip load_plugin + initialize_plugin: %r (base %s)' % (inst.name, cls.__mro__[1].__name__)
        check('initialize_plugin ran initialize() and patched', getattr(KINDLE.sanitize_callback, '_kun_patched', False))
    except Exception as e:
        import traceback
        traceback.print_exc()
        check('zip loads via load_plugin', False, repr(e))
    print('load route:', loaded_via)

    # load_plugin calls initialize(), which patches. If not, fall back to src import.
    if not getattr(KINDLE.sanitize_callback, '_kun_patched', False):
        print('initialize() did not patch; falling back to sys.path import of src')
        sys.path.insert(0, os.path.join(ROOT, 'src'))
        import importlib.util
        spec = importlib.util.spec_from_file_location('kun_src', os.path.join(ROOT, 'src', '__init__.py'))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        mod.apply_patch()
    check('B0 patched', getattr(KINDLE.sanitize_callback, '_kun_patched', False))

    # Case B: after patch
    base, p = make_path(dev, '三體', ['劉慈欣'])
    print('B path:', p)
    name = os.path.basename(p)
    check('B after patch: title and author in path', '三體' in p and '劉慈欣' in p)
    check('B extension is .epub', name.endswith('.epub'))

    # Case C: illegal characters
    base, p = make_path(dev, '三體：黑暗森林?/測試', ['劉慈欣'])
    print('C path:', p)
    parts = rel_parts(base, p)
    bad = [c for part in parts for c in part if c in BAD]
    check('C no illegal characters in components', not bad, repr(bad))
    check('C CJK kept', '黑暗森林' in p and '測試' in p)

    # Case C2: ASCII colon, question mark, slash, backslash
    base, p = make_path(dev, '三體:黑暗森林?/測試\\x*"<>|', ['劉慈欣'])
    print('C2 path:', p)
    parts = rel_parts(base, p)
    bad = [c for part in parts for c in part if c in BAD]
    check('C2 no illegal characters (ASCII)', not bad, repr(bad))
    check('C2 CJK kept', '黑暗森林' in p and '測試' in p)

    # Case D: apply twice -> one wrapper layer
    from importlib import import_module
    first = KINDLE.sanitize_callback
    sys.path.insert(0, os.path.join(ROOT, 'src'))
    import importlib.util
    spec = importlib.util.spec_from_file_location('kun_src2', os.path.join(ROOT, 'src', '__init__.py'))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.apply_patch()
    mod.apply_patch()
    second = KINDLE.sanitize_callback
    orig = getattr(second, '_kun_orig', None)
    check('D same wrapper after repeat apply', first is second)
    check('D only one layer (orig is not a patched wrapper)', orig is not None and not getattr(orig, '_kun_patched', False))

    failed = [l for l, ok in results if not ok]
    print('\n%d checks, %d failed' % (len(results), len(failed)))
    return 1 if failed else 0


if __name__ == '__main__':
    rc = main()
    sys.exit(rc)
