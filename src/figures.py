"""Figure export for the portfolio layer.

Every chart that should end up in a public/ view needs a PNG in public/img/.
There are two ways to produce one:

    from figures import save_fig, enable_autosave, name_next

    # 1. explicit -- when a figure handle is at hand (new result charts)
    fig, ax = plt.subplots()
    ...
    save_fig("model-progression", fig)

    # 2. automatic -- for notebooks full of inline plt/sns calls
    enable_autosave("exploring")     # once, in the setup cell
    name_next("rain-season")         # optional, right before a plot
    ...

Autosave catches both plots that call plt.show() and plots that are only
rendered by the inline backend at the end of a cell -- the latter is why the
post_execute hook exists next to the plt.show patch.

Ported from zh-tram-flow (src/zh_tram_flow/config.py::auto_export), which
decorates named plot functions. This project plots inline instead, so the
interception is exposed directly rather than as a decorator.
"""

from __future__ import annotations

import re
from contextlib import contextmanager
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent

PATHS = {
    "root": PROJECT_ROOT,
    "data": PROJECT_ROOT / "data",
    "models": PROJECT_ROOT / "models",
    "public": PROJECT_ROOT / "public",
    "figures": PROJECT_ROOT / "public" / "img",
}

DPI = 150

# ── Chart style ────────────────────────────────────────────────────────────
# Categorical slots 1 and 2 of the workspace default palette, validated for
# colour-vision deficiency against the light chart surface (worst adjacent
# CVD dE 24.7, normal-vision dE 33.6, both well clear of the floors).
# Charts are exported as PNG for the public/ views, so identity never rests on
# colour alone -- every multi-series chart also carries a legend or direct
# labels.
PALETTE = {
    "blue":   "#2a78d6",   # slot 1 -- the default single series
    "orange": "#eb6834",   # slot 2 -- the second series
    "muted":  "#b8b7b1",   # de-emphasised marks ("highlight one, grey the rest")
    "grid":   "#e6e5e1",
    "ink":    "#0b0b0b",
    "ink_2":  "#52514e",
    "surface": "#fcfcfb",
}

# Single-hue sequential ramp (blue, light -> dark) for magnitude encodings.
SEQUENTIAL = ["#cde2fb", "#9ec5f4", "#6da7ec", "#3987e5", "#256abf", "#184f95", "#0d366b"]


def apply_style() -> None:
    """Shared look for every chart that ends up in public/img/.

    Thin marks, a hairline solid grid one shade off the surface, no top/right
    spines. Call once per notebook, after the imports.
    """
    import matplotlib as mpl

    mpl.rcParams.update({
        "figure.facecolor": PALETTE["surface"],
        "axes.facecolor": PALETTE["surface"],
        "axes.edgecolor": PALETTE["grid"],
        "axes.labelcolor": PALETTE["ink_2"],
        "axes.titlecolor": PALETTE["ink"],
        "axes.titlesize": 12,
        "axes.titleweight": "medium",
        "axes.labelsize": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.color": PALETTE["grid"],
        "grid.linewidth": 0.8,
        "grid.linestyle": "-",          # never dashed -- dashes read as "threshold"
        "xtick.color": PALETTE["ink_2"],
        "ytick.color": PALETTE["ink_2"],
        "xtick.labelsize": 9,
        "ytick.labelsize": 9,
        "axes.axisbelow": True,      # grid never draws over the marks
        "legend.frameon": False,
        "legend.fontsize": 9,
        "lines.linewidth": 2.0,
        "font.size": 10,
    })

_MARK = "_figures_autosaved"

_state = {
    "prefix": None,
    "counter": 0,
    "next_name": None,
    "original_show": None,
    "hook": None,
    "written": [],
    "quiet": False,
}


def slugify(name: str) -> str:
    """Lowercase, dash-separated, filesystem-safe stem."""
    stem = re.sub(r"[^a-z0-9]+", "-", str(name).strip().lower())
    return stem.strip("-") or "figure"


def figures_dir() -> Path:
    d = PATHS["figures"]
    d.mkdir(parents=True, exist_ok=True)
    return d


def _has_content(fig) -> bool:
    """Skip blank canvases so they never reach public/img/."""
    axes = fig.get_axes()
    if not axes:
        return False
    return any(
        ax.has_data() or ax.get_title() or ax.images or ax.patches or ax.texts
        for ax in axes
    )


def _write(fig, stem: str, dpi: int) -> Path | None:
    if not _has_content(fig):
        return None
    out = figures_dir() / f"{stem}.png"
    fig.savefig(out, dpi=dpi, bbox_inches="tight", facecolor=fig.get_facecolor())
    _state["written"].append(out)
    if not _state["quiet"]:
        print(f"  saved -> public/img/{out.name}")
    return out


def save_fig(name: str, fig=None, *, dpi: int = DPI) -> Path | None:
    """Save one figure under an explicit name. Returns the path, or None if empty."""
    import matplotlib.pyplot as plt

    fig = fig if fig is not None else plt.gcf()
    out = _write(fig, slugify(name), dpi)
    if out is not None:
        setattr(fig, _MARK, True)
    return out


def name_next(name: str) -> None:
    """Give the next auto-saved figure an explicit name instead of a counter."""
    _state["next_name"] = slugify(name)


def _next_stem() -> str:
    explicit = _state.pop("next_name", None)
    _state["next_name"] = None
    if explicit:
        return explicit
    _state["counter"] += 1
    prefix = _state["prefix"] or "figure"
    return f"{prefix}-{_state['counter']:02d}"


def _save_open_figures(dpi: int = DPI) -> None:
    """Save every open figure that autosave has not written yet."""
    import matplotlib.pyplot as plt

    for num in plt.get_fignums():
        fig = plt.figure(num)
        if getattr(fig, _MARK, False):
            continue
        setattr(fig, _MARK, True)
        stem = _next_stem()
        if _write(fig, stem, dpi) is None:
            # nothing written -- give the counter/name back
            if stem.startswith((_state["prefix"] or "figure") + "-"):
                _state["counter"] -= 1


def _install_flush_hook(dpi: int):
    """Run before the inline backend clears figures that were never shown."""
    try:
        from IPython import get_ipython
    except ImportError:
        return None

    ip = get_ipython()
    if ip is None:
        return None

    def _hook():
        _save_open_figures(dpi)

    # The inline backend flushes (and closes) figures in its own post_execute
    # callback. Re-register it after ours so ours always runs first.
    flush = None
    try:
        from matplotlib_inline import backend_inline

        flush = backend_inline.flush_figures
        ip.events.unregister("post_execute", flush)
    except (ImportError, ValueError):
        flush = None

    ip.events.register("post_execute", _hook)
    if flush is not None:
        ip.events.register("post_execute", flush)
    return _hook


def enable_autosave(prefix: str, *, dpi: int = DPI, quiet: bool = False) -> None:
    """Write every figure produced from here on into public/img/.

    prefix : stem for unnamed figures, e.g. "exploring" -> exploring-01.png
    """
    import matplotlib.pyplot as plt

    if _state["original_show"] is not None:
        disable_autosave(quiet=True)

    _state.update(
        prefix=slugify(prefix), counter=0, next_name=None, written=[], quiet=quiet
    )

    original_show = plt.show
    _state["original_show"] = original_show

    def _saving_show(*args, **kwargs):
        _save_open_figures(dpi)
        return original_show(*args, **kwargs)

    plt.show = _saving_show
    _state["hook"] = _install_flush_hook(dpi)

    if not quiet:
        print(f"autosave on -> {figures_dir().relative_to(PROJECT_ROOT)}/{_state['prefix']}-NN.png")


def disable_autosave(*, quiet: bool = False) -> list[Path]:
    """Stop autosaving. Returns the paths written since enable_autosave()."""
    import matplotlib.pyplot as plt

    if _state["original_show"] is not None:
        plt.show = _state["original_show"]
        _state["original_show"] = None

    if _state["hook"] is not None:
        try:
            from IPython import get_ipython

            ip = get_ipython()
            if ip is not None:
                ip.events.unregister("post_execute", _state["hook"])
        except (ImportError, ValueError):
            pass
        _state["hook"] = None

    written = list(_state["written"])
    if not quiet:
        print(f"autosave off -- {len(written)} figure(s) written")
    return written


@contextmanager
def autosave(prefix: str, *, dpi: int = DPI, quiet: bool = False):
    """Context-manager form, for scripts rather than notebook cells."""
    enable_autosave(prefix, dpi=dpi, quiet=quiet)
    try:
        yield
    finally:
        disable_autosave(quiet=quiet)


def written() -> list[Path]:
    """Paths written since the last enable_autosave()."""
    return list(_state["written"])
