#SceneRender - a master sprite group with webgl scene mechanics
#Copyright (c) 2026 - MIT License

platform = None

# __pragma__('skip')
import pygame as pg
platform = 'pc'
# __pragma__('noskip')

if platform is None:
    import pyjsdl as pg
    platform = 'js'


class SceneRender:
    """
    SceneRender object.

    A master group that takes sprites, sprite groups (OrderedUpdates,
    LayeredUpdates, ...), non-sprite objects, and lists of objects.

    Children are drawn in layer order: an explicit layer set via
    change_layer, else the child's own _layer attribute (an integer),
    else attachment order. Each child group draws its own sprites in
    its own order.

    Optional arguments:
        screen -- display surface used by draw() when no surface is given
        background -- surface blitted first each draw (webgl persistence)
        persist -- True re-renders every draw; False only when dirty
        auto -- True registers the scene as the per-frame callback (JS)
    """

    def __init__(self, screen=None, background=None, persist=True,
                 auto=False):
        self.screen = screen
        self.background = background
        self.persist = persist
        self.auto = auto
        self._update_fn = None
        self._children = []
        self._layers = []
        self._ordered = None    # cached layer order; None = recompute
        self._dirty = True
        if auto:
            self.set_auto()

    def __str__(self):
        s = '<SceneRender({} children)>'
        return s.format(len(self._children))

    def __repr__(self):
        return self.__str__()

    def __iter__(self):
        return iter(self._children)

    def __getitem__(self, index):
        return self._children[index]

    def __len__(self):
        return len(self._children)

    def __contains__(self, child):
        return self._index_of(child) >= 0

    def __bool__(self):
        return len(self._children) > 0

    @property
    def dirty(self):
        """
        Dirty flag used by persist=False mode.

        Set True to force the next draw to re-render (e.g. after moving
        a sprite's rect directly). add/remove/change_layer set it
        automatically.
        """
        return self._dirty

    @dirty.setter
    def dirty(self, value):
        self._dirty = value

    def _index_of(self, child):
        for i, c in enumerate(self._children):
            if c is child:
                return i
        return -1

    def _flatten(self, items):
        out = []
        for item in items:
            if isinstance(item, list) or isinstance(item, tuple):
                out.extend(self._flatten(item))
            else:
                out.append(item)
        return out

    def _layer_of(self, child):
        return self._layer_of_index(self._index_of(child))

    def _layer_of_index(self, i):
        """
        Layer value of the child at index i.

        Index-based variant of _layer_of used by draw()'s sort so the
        key lookup is O(1) instead of re-scanning _children per
        comparison.
        """
        if i < 0:
            return 0
        if self._layers[i] is not None:
            return self._layers[i]
        child = self._children[i]
        if hasattr(child, '_layer') and child._layer is not None:
            return child._layer
        return i

    def _invalidate(self):
        """
        Mark the scene dirty and drop the cached draw order.

        Called by every structural mutation (add/remove/empty/
        change_layer). The draw order is cached so per-frame draw() is
        O(n); it is recomputed on the next draw after a mutation.
        """
        self._dirty = True
        self._ordered = None

    # __pragma__ ('kwargs')

    def add(self, *children, layer=None):
        """
        Add child(ren) to the scene.

        Accepts sprites, sprite groups, non-sprite objects, and lists
        of any of these. Lists are flattened; groups are added as a
        single child.

        If layer is given, it is used as the draw layer for every child
        added by this call (as in LayeredUpdates.add); otherwise the
        child's own _layer attribute (an integer) or attachment order is
        used.
        """
        for child in self._flatten(children):
            if self._index_of(child) < 0:
                self._children.append(child)
                self._layers.append(layer)
        self._invalidate()
        return None

    # __pragma__ ('nokwargs')

    def remove(self, *children):
        """
        Remove child(ren) from the scene.
        """
        for child in self._flatten(children):
            i = self._index_of(child)
            if i >= 0:
                self._children.pop(i)
                self._layers.pop(i)
        self._invalidate()
        return None

    # __pragma__ ('kwargs')

    def has(self, *children, deep=False):
        """
        Check if all child(ren) are in the scene.

        By default a child is in the scene only if it is a direct child
        (a group added as a single child is itself in the scene, but
        its sprites are not). With deep=True, membership delegates to
        each child's own has() method, so a sprite inside a child group
        counts as in the scene. deep uses each child's native
        membership, so it costs roughly one group query per child.
        """
        for child in self._flatten(children):
            if self._index_of(child) < 0:
                if not deep or not self._has_deep(child):
                    return False
        return True

    # __pragma__ ('nokwargs')

    def _has_deep(self, child):
        """
        True if child is a direct child or reported by any child's
        has() method.
        """
        if self._index_of(child) >= 0:
            return True
        for container in self._children:
            if hasattr(container, 'has'):
                if container.has(child):
                    return True
        return False

    def sprites(self):
        """
        Return list of children in the scene.
        """
        return list(self._children)

    def empty(self):
        """
        Empty the scene.
        """
        self._children[:] = []
        self._layers[:] = []
        self._invalidate()
        return None

    def change_layer(self, child, layer):
        """
        Set the draw layer of a child.
        """
        i = self._index_of(child)
        if i >= 0:
            self._layers[i] = layer
            self._invalidate()
        return None

    def update(self, *args):
        """
        Update children by calling their update method.

        Recurses into child groups and lists. Objects without an update
        method are skipped.
        """
        for child in self._children:
            self._update_child(child, *args)
        return None

    def js_update(self, *args):
        self.update(*args)

    def _update_child(self, child, *args):
        if isinstance(child, list) or isinstance(child, tuple):
            for c in child:
                self._update_child(c, *args)
        elif hasattr(child, 'update'):
            child.update(*args)

    def draw(self, surface=None):
        """
        Draw the scene on surface.

        Re-blits the background (if set) then every child in layer
        order. Returns list of Rect updated, for display.update.

        A child is drawn by its draw(surface) method if it has one
        (sprite groups, drawable objects), else by blitting its image
        at its rect if it has both (sprites, sprite-like objects).
        A drawable's draw method should return a Rect or list of Rects.
        """
        if surface is None:
            surface = self.screen
        if surface is None:
            return []
        if not self.persist and not self._dirty:
            return []
        rects = []
        if self.background is not None:
            rects.append(surface.blit(self.background, (0, 0)))
        if self._ordered is None:
            # O(n log n) recompute, cached until the scene structure
            # changes. Sort (index, child) pairs by layer, using the
            # index directly (the old key=self._layer_of re-scanned
            # _children per comparison, O(n^2 log n)). Build the pairs
            # as a list first: Transcrypt's sorted() calls .sort() on
            # its argument, and enumerate() yields an iterator, not an
            # array.
            pairs = [(i, self._children[i])
                     for i in range(len(self._children))]
            self._ordered = [p[1] for p in sorted(
                pairs, key=lambda p: self._layer_of_index(p[0]))]
        for child in self._ordered:
            rects.extend(self._draw_child(surface, child))
        self._dirty = False
        return rects

    def render(self, surface=None):
        """
        Alias for draw.
        """
        return self.draw(surface)

    def _draw_child(self, surface, child):
        if isinstance(child, list) or isinstance(child, tuple):
            rects = []
            for c in child:
                rects.extend(self._draw_child(surface, c))
            return rects
        if hasattr(child, 'draw'):
            return self._rects_of(child.draw(surface))
        if hasattr(child, 'image') and hasattr(child, 'rect'):
            return [surface.blit(child.image, child.rect)]
        return []

    def _rects_of(self, result):
        if result is None:
            return []
        if isinstance(result, list) or isinstance(result, tuple):
            return list(result)
        return [result]

    def clear(self, surface, background=None):
        """
        No-op under the webgl scene model.

        The display stage is cleared each frame and draw() re-blits the
        background first, so no explicit clear is needed. Kept for
        Group API parity.
        """
        return None

    def frame(self):
        """
        Run one frame: the update function (if any) then draw.

        Used by auto mode as the per-frame callback.
        """
        if self._update_fn is not None:
            self._update_fn()
        return self.draw()

    def set_auto(self, update_fn=None):
        """
        Register the scene as the per-frame callback (JS engines).

        Each frame the engine calls frame(): update_fn() then draw().
        On PC (no set_callback) the update_fn is stored and the app
        calls frame() each frame instead.
        """
        self._update_fn = update_fn
        if hasattr(pg, 'set_callback'):
            pg.set_callback(self.frame)
        return None

