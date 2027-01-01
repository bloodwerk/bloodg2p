#!/bin/sh
set -eu
root=$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)
wandler=${WANDLER_ROOT:-"$root/../../wandler"}
cd "$root"
python3 tools/generate_g2lex_fixture.py --g2lex-root "$wandler/g2lex" --out tests/fixtures/g2lex/basic.g2lex
python3 tools/generate_malformed_g2lex.py --input tests/fixtures/g2lex/basic.g2lex --out-dir tests/fixtures/g2lex/malformed
python3 tools/generate_language_fixture.py --kokorog2p-root "$wandler/kokorog2p" --g2lex-root "$wandler/g2lex" --lexphon-root "$wandler/lexphon" --out tests/fixtures/languages/golden.tsv
python3 tools/generate_kokoro_vocab.py --config "$wandler/kokorog2p/kokorog2p/data/kokoro_config.json" --out src/kokoro_vocab.blood
python3 tools/generate_kokoro_fixture.py --kokorog2p-root "$wandler/kokorog2p" --g2lex-root "$wandler/g2lex" --lexphon-root "$wandler/lexphon" --out tests/fixtures/kokoro/golden.tsv
python3 tools/generate_codec_tables.py --kitteng2p-root "$wandler/kitteng2p" --g2lex-root "$wandler/g2lex" --lexphon-root "$wandler/lexphon" --inflectg2p-root "$wandler/inflectg2p" --espeakng-root "$wandler/espeakng-runtime" --out src/codec_tables.blood
python3 tools/generate_other_codec_fixture.py --kitteng2p-root "$wandler/kitteng2p" --g2lex-root "$wandler/g2lex" --lexphon-root "$wandler/lexphon" --inflectg2p-root "$wandler/inflectg2p" --espeakng-root "$wandler/espeakng-runtime" --piperg2p-root "$wandler/piperg2p" --out tests/fixtures/codecs/golden.tsv
echo "all fixtures regenerated"
