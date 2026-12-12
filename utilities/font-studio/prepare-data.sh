#!/bin/sh
set -eu
cd "$1"
curl -fsSL https://registry.npmjs.org/hanzi-writer-data/-/hanzi-writer-data-2.0.1.tgz -o hanzi.tgz
curl -fsSL https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/4.1.0/chi_tra.traineddata -o chi_tra.traineddata
sha256sum -c <<'SUM'
72baf3d82b114e60d6e40ea05f24d2262a05cd39d544e2f322ba2fceb7beff15  hanzi.tgz
529c5b5797d64b126065cd55f2bb4c7fd7b15790798091b1ff259941a829330b  chi_tra.traineddata
SUM
tar xzf hanzi.tgz
