// Whether the window is minimised. Wayland stops asking a hidden window for pictures, X11 goes on taking them and only
// sends an event, which the window's toolkit passes over. It takes its events with the function below, so this program
// defines that one itself, looks at what comes by and hands everything on.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <stdint.h>

// <xcb/xproto.h>, which not every machine that builds this has: an unmap or map event's head.
enum { UNMAPPED = 18, MAPPED = 19 };
typedef struct {
    uint8_t type, pad;
    uint16_t sequence;
    uint32_t event, window;
} event_t;

// Only the window's thread sets and reads it.
static uint32_t hidden = 0;

int32_t chillifries_hidden(void);
int32_t chillifries_hidden(void) { return hidden != 0; }

void chillifries_seen(const event_t *e);
void chillifries_seen(const event_t *e) {
    uint8_t type = e->type & 127;
    if (type == UNMAPPED) hidden = e->window;
    else if (type == MAPPED && e->window == hidden) hidden = 0;
}

event_t *xcb_poll_for_event(void *c);
event_t *xcb_poll_for_event(void *c) {
    static event_t *(*real)(void *) = 0;
    if (!real) real = (event_t *(*)(void *))dlsym(RTLD_NEXT, "xcb_poll_for_event");
    event_t *e = real ? real(c) : 0;
    if (e) chillifries_seen(e);
    return e;
}
