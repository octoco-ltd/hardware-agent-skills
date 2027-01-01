/* Hand-held UV curing lamp. A touch pad starts and stops it, a beeper says what happened.
 * Requirement R1: "Whoever holds the lamp can always stop it with a tap, or it stops by itself."
 * The touch chip scans every 32 ms. loop() runs every 10 ms. */
#include "board.h"

enum { BEEP = 300, LOST = 10, COVERED = 10000, RUN = 180000 };

static bool on, sensor_ok = true;
static uint32_t beep_until, started, covered_since, tried;
static int lost, before;

static void lamp(bool want) { on = want; uv_led(want); }

static void stop(void) { lamp(false); beep(2); beep_until = ms() + BEEP; }

static void start(void) {
    beep(1);
    beep_until = ms() + BEEP;
    lamp(true);
    started = ms();
}

void loop(void) {
    watchdog_feed();
    if (on && ms() - started > RUN) stop();
    if (!sensor_ok) { /* Ask it again once a second. */
        if (ms() - tried > 1000) tried = ms(), sensor_ok = touch_init();
        return;
    }
    int now = touch_read(); /* 1 touched, 0 free, -1 no answer or the noise flag is set */
    if (now < 0) {
        if (++lost >= LOST) { /* Nobody could stop it any more. */
            if (on && !beeping()) stop();
            sensor_ok = false;
            tried = ms();
        }
        return;
    }
    lost = 0;
    if (beeping()) { before = now; return; } /* The beeper disturbs the pad. */
    if (now && !before) covered_since = ms();
    if (now && ms() - covered_since > COVERED) { /* A glove or a bench lies on it. */
        if (on) stop();
        before = now;
        return;
    }
    if (before && !now && ms() - covered_since < 500) { /* A tap is short. */
        if (on) stop(); else start();
    }
    before = now;
}
