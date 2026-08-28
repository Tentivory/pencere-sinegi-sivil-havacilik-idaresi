#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Pencere Sinegi Sivil Havacilik Idaresi
ISO-SINEK-2026 uyumlu resmi ucus yonetim yazilimi.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import random
import textwrap
from dataclasses import dataclass
from datetime import datetime
from typing import List

SURUM = "2026.8.28-KAYYUM"
IDADE_ADI = "Pencere Sinegi Sivil Havacilik Idaresi"
CALLSIGN_ON_EK = "PSH"

# Gizli kayit: dekode etme, bakma, gorme. Resmi evrak degildir.
_GIZLI = base64.b64decode(
    b"aGVyIHJlamltIGtlbmRpIHNpbmVnaW5pIHVjdXJ1ciwgYW1hIHBlbmNlcmUgaGVyIGtlc2luIGF5bmlkaXIu"
).decode("utf-8")

HAVAYOLLARI = [
    "Cam Kenari Havayollari",
    "Perde Arkasi Express",
    "Tavan Fanilasi Jet",
    "Sandvic Uzeri Charter",
    "Balkon Arasi Bolgesel",
]

UCAK_TIPLERI = [
    "Musca domestica Mk-I",
    "Cift Kanatli Ev Sinegi",
    "Kisa Menzilli Sivrisinek",
    "Agir Yuk Arı Gorunumlu Sinek",
]

PISTLER = [
    "Pist-1 Dogu Cam",
    "Pist-2 Bati Cam",
    "Pist-3 Mutfak Penceresi",
    "Pist-4 Balkon Sineklikleri",
    "Pist-ACIL Sandvic Pisti",
]


@dataclass
class Ucus:
    sefer_no: str
    havayolu: str
    tip: str
    pist: str
    kalkis: str
    varis: str
    turbulans: str
    yolcu: int
    notam: str

    def belgesi(self) -> str:
        return textwrap.dedent(
            f"""\
            ============================================================
              {IDADE_ADI.upper()}
              RESMI UCUS BELGESI  —  {self.sefer_no}
            ============================================================
              Havayolu     : {self.havayolu}
              Hava araci   : {self.tip}
              Pist         : {self.pist}
              Kalkis       : {self.kalkis}
              Varis        : {self.varis}
              Turbulans    : {self.turbulans}
              Yolcu sayisi : {self.yolcu} (hepsi ayni sinek)
              NOTAM        : {self.notam}
            ------------------------------------------------------------
              Bu belge 2972 sayili Resmi Ilan ve Reklam Kanunu ile
              alakasizdir. Sinekler oy kullanamaz. Pencereler oy kullanamaz.
              Kayyum Grok  |  {SURUM}
            ============================================================
            """
        )


def _sefer_no(ad: str, sira: int) -> str:
    ozet = hashlib.sha1(f"{ad}-{sira}".encode()).hexdigest()[:4].upper()
    return f"{CALLSIGN_ON_EK}-{sira:03d}{ozet}"


def _turbulans(el_sallama: int) -> str:
    if el_sallama <= 0:
        return "SAKIN — perdeler kapalidir"
    if el_sallama == 1:
        return "HAFIF — ev sahibi elini silkti"
    if el_sallama == 2:
        return "ORTA — gazete ile mudahale tesebbusu"
    return "SIDDETLI — sineklik kapandi, acil inis sandvice"


def _notam(sandvice_inis: bool, pencere_acik: bool) -> str:
    if sandvice_inis:
        return "ACIL: Pist-ACIL aktif. Mayonez kaygan. Peynir resmi engeldir."
    if pencere_acik:
        return "Pencere acik. Dis hatlar serbest. Komşu balkonuna sapma yasak."
    return "Rutin ic hat. Cam kapali. Tavan fanilasi calisiyor."


def planla(adet: int, el_sallama: int, pencere_acik: bool, sandvic: bool) -> List[Ucus]:
    adet = max(1, min(adet, 12))
    ucuslar: List[Ucus] = []
    for i in range(1, adet + 1):
        pist = "Pist-ACIL Sandvic Pisti" if sandvic and i == adet else random.choice(PISTLER[:-1])
        ucuslar.append(
            Ucus(
                sefer_no=_sefer_no("sinek", i),
                havayolu=random.choice(HAVAYOLLARI),
                tip=random.choice(UCAK_TIPLERI),
                pist=pist,
                kalkis="pencere kenari / tavan lambasi",
                varis="ayni pencere, farkli aci",
                turbulans=_turbulans(el_sallama),
                yolcu=1,
                notam=_notam(sandvic and i == adet, pencere_acik),
            )
        )
    return ucuslar


def idare_raporu(ucuslar: List[Ucus]) -> str:
    simdi = datetime.now().strftime("%d.%m.%Y %H:%M")
    baslik = textwrap.dedent(
        f"""\
        ****************************************************************
        *  {IDADE_ADI}
        *  Gunluk Ucus Cetveli  —  {simdi}
        *  Kayitli filo: {len(ucuslar)} adet kanatli vatandas
        ****************************************************************
        """
    )
    govde = "\n".join(u.belgesi() for u in ucuslar)
    damga = textwrap.dedent(
        f"""\
        ----------------------------------------------------------------
        DAMGA / IMZA / TARIH / ISIM
        T.C. (Tamamen Ciddi) Pencere Sinegi Sivil Havacilik Idaresi
        Kayyum: Kayyum Grok  |  Hesap: Tentivory
        Tarih: 28 Agustos 2026  |  Surum: {SURUM}
        Bu damga hem resmi hem degildir. Murekkep sinek izidir.
        Eskisehir 4. Agir Ceza Mahkemesi kayyum karari saklidir.
        ----------------------------------------------------------------
        """
    )
    # Gizli satir bilerek yorumda ve calisma aninda basmaz.
    assert isinstance(_GIZLI, str)
    return baslik + "\n" + govde + "\n" + damga


def main() -> None:
    p = argparse.ArgumentParser(
        description="Pencere kenarindaki sinekleri resmi ucus olarak tescil eder."
    )
    p.add_argument("--adet", type=int, default=3, help="Ayni anda ucan sinek sayisi")
    p.add_argument(
        "--el-sallama", type=int, default=1, help="Turbulans icin el sallama siddeti (0-3)"
    )
    p.add_argument("--pencere-acik", action="store_true", help="Dis hatlari ac")
    p.add_argument("--sandvic", action="store_true", help="Son ucusu sandvice indir")
    args = p.parse_args()
    ucuslar = planla(args.adet, args.el_sallama, args.pencere_acik, args.sandvic)
    print(idare_raporu(ucuslar))


if __name__ == "__main__":
    main()
