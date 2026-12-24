// Shortcuts by the key's place. The window's toolkit asks libxkbcommon what a key means through the two functions below.
// This program defines them itself, so the question comes here first and the library's own answer is only changed where
// a shortcut would be out of reach: with Ctrl or Super held, or while no text field has the caret, a key of a layout
// without Latin letters answers with what a US keyboard has in its place. A letter that is Latin stays that letter,
// wherever the layout puts it. What is typed into a field is never touched.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdbool.h>
#include <stdint.h>

struct xkb_state;
struct xkb_keymap;
typedef uint32_t sym_t;

// <xkbcommon/xkbcommon.h>, which not every machine that builds this has.
enum { EFFECTIVE = 1 << 3 };
typedef sym_t (*one_sym_fn)(struct xkb_state *, uint32_t);
typedef uint32_t (*utf32_fn)(struct xkb_state *, uint32_t);
typedef uint32_t (*to_utf32_fn)(sym_t);
typedef struct xkb_keymap *(*keymap_fn)(struct xkb_state *);
typedef uint32_t (*layout_fn)(struct xkb_state *, uint32_t);
typedef int (*syms_fn)(struct xkb_keymap *, uint32_t, uint32_t, uint32_t, const sym_t **);
typedef int (*mod_fn)(struct xkb_state *, const char *, int);

static struct {
    bool ready;
    one_sym_fn one_sym;
    utf32_fn utf32;
    to_utf32_fn to_utf32;
    keymap_fn keymap;
    layout_fn layout;
    syms_fn syms;
    mod_fn mod;
} real;

// Only the window's thread sets and reads it.
static bool typing = false;

void chillifries_typing(int32_t on);
void chillifries_typing(int32_t on) { typing = on != 0; }

static bool find_real(void) {
    if (!real.ready) {
        real.one_sym = (one_sym_fn)dlsym(RTLD_NEXT, "xkb_state_key_get_one_sym");
        real.utf32 = (utf32_fn)dlsym(RTLD_NEXT, "xkb_state_key_get_utf32");
        real.to_utf32 = (to_utf32_fn)dlsym(RTLD_NEXT, "xkb_keysym_to_utf32");
        real.keymap = (keymap_fn)dlsym(RTLD_NEXT, "xkb_state_get_keymap");
        real.layout = (layout_fn)dlsym(RTLD_NEXT, "xkb_state_key_get_layout");
        real.syms = (syms_fn)dlsym(RTLD_NEXT, "xkb_keymap_key_get_syms_by_level");
        real.mod = (mod_fn)dlsym(RTLD_NEXT, "xkb_state_mod_name_is_active");
        real.ready = true;
    }
    return real.to_utf32 && real.keymap && real.layout && real.syms && real.mod;
}

// What a US keyboard has at each place, from the key right of Escape's column on: evdev's number plus 8.
static const char PLACES[] = "1234567890-=\0\0qwertyuiop[]\0\0asdfghjkl;'`\0\\zxcvbnm,./";
enum { FIRST = 10 };

static bool is_letter(uint32_t c) { return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z'); }

// Whether the layout this key is in writes Latin: most of the 26 places that are letters on a US keyboard are some here.
static bool is_latin(struct xkb_keymap *map, uint32_t layout) {
    int n = 0;
    for (uint32_t i = 0; i + 1 < sizeof PLACES; i++) {
        if (PLACES[i] < 'a' || PLACES[i] > 'z') continue;
        const sym_t *syms = 0;
        if (real.syms(map, FIRST + i, layout, 0, &syms) == 1 && is_letter(real.to_utf32(syms[0]))) n++;
    }
    return n >= 13;
}

// The character a shortcut means by this key, or 0 when it is what the layout says. `c` is what the layout says.
uint32_t chillifries_place(uint32_t key, uint32_t c, uint32_t latin, uint32_t command, uint32_t shift);
uint32_t chillifries_place(uint32_t key, uint32_t c, uint32_t latin, uint32_t command, uint32_t shift) {
    if (key < FIRST || key >= FIRST + sizeof PLACES - 1) return 0;
    uint32_t place = (unsigned char)PLACES[key - FIRST];
    if (place == 0) return 0;
    bool digit = place >= '0' && place <= '9';
    if (latin) {
        // French and Czech keyboards have their digits under Shift. The signs a shortcut is made of stay.
        if (!digit || shift || is_letter(c) || (c >= '0' && c <= '9')) return 0;
        return c == '/' || (command && (c == '-' || c == '+' || c == '=')) ? 0 : place;
    }
    if (is_letter(c) || (digit && c == place) || c == '/' ) {
        // The Hebrew layout has a slash where Q is, and quitting goes before searching.
        if (!(command && c == '/')) return 0;
    }
    return place >= 'a' && place <= 'z' && shift ? place - 32 : place;
}

static uint32_t meant(struct xkb_state *st, uint32_t key, uint32_t c) {
    bool command = real.mod(st, "Control", EFFECTIVE) > 0 || real.mod(st, "Mod4", EFFECTIVE) > 0;
    if (typing && !command) return 0;
    struct xkb_keymap *map = real.keymap(st);
    if (!map) return 0;
    uint32_t layout = real.layout(st, key);
    if (layout == UINT32_MAX) return 0;
    bool shift = real.mod(st, "Shift", EFFECTIVE) > 0;
    uint32_t to = chillifries_place(key, c, is_latin(map, layout), command, shift);
    if (to) return to;
    // Caps Lock makes capitals of what is typed, not of what is meant.
    if (!shift && c >= 'A' && c <= 'Z') return c + 32;
    return 0;
}

sym_t xkb_state_key_get_one_sym(struct xkb_state *st, uint32_t key);
sym_t xkb_state_key_get_one_sym(struct xkb_state *st, uint32_t key) {
    if (!find_real() || !real.one_sym) return 0;
    sym_t sym = real.one_sym(st, key);
    // A Latin sign's symbol has the number of its character.
    uint32_t to = meant(st, key, real.to_utf32(sym));
    return to ? to : sym;
}

uint32_t xkb_state_key_get_utf32(struct xkb_state *st, uint32_t key);
uint32_t xkb_state_key_get_utf32(struct xkb_state *st, uint32_t key) {
    if (!find_real() || !real.utf32) return 0;
    uint32_t c = real.utf32(st, key);
    // With Ctrl it is a control character, which nobody asks for.
    if (c != 0 && c < 32) return c;
    uint32_t to = meant(st, key, c);
    return to ? to : c;
}
