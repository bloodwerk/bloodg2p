#include "bloodg2p.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

int main(void) {
    assert(bg2p_abi_version() == 1u);
    const char *lang = "en-US";
    uint64_t h = bg2p_engine_new((const uint8_t *)lang, strlen(lang));
    assert(h != 0);
    const char *bad_lang = "xx-YY";
    assert(bg2p_engine_new((const uint8_t *)bad_lang, strlen(bad_lang)) == 0);

    const char *text = "cat";
    uint64_t needed = 0;
    int rc = bg2p_phonemize(h, (const uint8_t *)text, strlen(text), NULL, 0, &needed);
    assert(rc == -2);
    assert(needed > 0);
    uint8_t *buf = malloc(needed);
    rc = bg2p_phonemize(h, (const uint8_t *)text, strlen(text), buf, needed, &needed);
    assert(rc == 0);
    assert(memcmp(buf, "k\xc3\xa6t", 4) == 0);
    free(buf);

    needed = 0;
    rc = bg2p_analyze_json(h, (const uint8_t *)text, strlen(text), NULL, 0, &needed);
    assert(rc == -2 && needed > 0);
    buf = malloc(needed + 1);
    rc = bg2p_analyze_json(h, (const uint8_t *)text, strlen(text), buf, needed, &needed);
    assert(rc == 0);
    buf[needed] = 0;
    assert(strstr((char *)buf, "\"tokens\"") != NULL);
    assert(strstr((char *)buf, "\"start_byte\":0") != NULL);
    assert(strstr((char *)buf, "\"source\":\"rules:en\"") != NULL);
    free(buf);

    uint8_t invalid[1] = {0xff};
    needed = 123;
    rc = bg2p_phonemize(h, invalid, 1, NULL, 0, &needed);
    assert(rc == 1);
    assert(needed == 0);
    needed = 0;
    rc = bg2p_last_error_message(h, NULL, 0, &needed);
    assert(rc == -2 && needed > 0);
    buf = malloc(needed + 1);
    rc = bg2p_last_error_message(h, buf, needed, &needed);
    assert(rc == 1);
    buf[needed] = 0;
    assert(strstr((char *)buf, "invalid UTF-8") != NULL);
    free(buf);

    assert(bg2p_engine_free(h) == 0);
    assert(bg2p_engine_free(h) == -1);
    assert(bg2p_engine_free(123456789ull) == -1);
    printf("C ABI OK\n");
    return 0;
}
