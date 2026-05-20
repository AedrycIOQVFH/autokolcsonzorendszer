from __future__ import annotations
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime, date
from typing import List
import re


class Auto(ABC):
    def __init__(self, rendszam: str, tipus: str, berleti_dij: int):
        self.set_rendszam(rendszam)
        self.set_tipus(tipus)
        self.set_berleti_dij(berleti_dij)

    def get_rendszam(self) -> str:
        return self.__rendszam

    def set_rendszam(self, rendszam: str) -> None:
        rendszam = rendszam.strip().upper()
        if not rendszam:
            raise ValueError("A rendszám nem lehet üres.")
        self.__rendszam = rendszam

    def get_tipus(self) -> str:
        return self.__tipus

    def set_tipus(self, tipus: str) -> None:
        tipus = tipus.strip()
        if not tipus:
            raise ValueError("A típus nem lehet üres.")
        self.__tipus = tipus

    def get_berleti_dij(self) -> int:
        return self.__berleti_dij

    def set_berleti_dij(self, berleti_dij: int) -> None:
        if berleti_dij <= 0:
            raise ValueError("A bérleti díjnak pozitív egész számnak kell lennie.")
        self.__berleti_dij = berleti_dij

    @abstractmethod
    def get_leiras(self) -> str:
        pass

    def __str__(self) -> str:
        return f"{self.get_rendszam()} - {self.get_tipus()} - {self.get_berleti_dij()} Ft/nap - {self.get_leiras()}"


class Szemelyauto(Auto):
    def __init__(self, rendszam: str, tipus: str, berleti_dij: int, ferohelyek_szama: int):
        super().__init__(rendszam, tipus, berleti_dij)
        self.set_ferohelyek_szama(ferohelyek_szama)

    def get_ferohelyek_szama(self) -> int:
        return self.__ferohelyek_szama

    def set_ferohelyek_szama(self, ferohelyek_szama: int) -> None:
        if ferohelyek_szama < 1:
            raise ValueError("A férőhelyek száma legalább 1 kell legyen.")
        self.__ferohelyek_szama = ferohelyek_szama

    def get_leiras(self) -> str:
        return f"Személyautó, {self.get_ferohelyek_szama()} férőhely"


class Teherauto(Auto):
    def __init__(self, rendszam: str, tipus: str, berleti_dij: int, rakter_kg: int):
        super().__init__(rendszam, tipus, berleti_dij)
        self.set_rakter_kg(rakter_kg)

    def get_rakter_kg(self) -> int:
        return self.__rakter_kg

    def set_rakter_kg(self, rakter_kg: int) -> None:
        if rakter_kg <= 0:
            raise ValueError("A raktér teherbírásának pozitívnak kell lennie.")
        self.__rakter_kg = rakter_kg

    def get_leiras(self) -> str:
        return f"Teherautó, {self.get_rakter_kg()} kg teherbírás"


@dataclass
class Berles:
    azonosito: int
    auto: Auto
    berlo_nev: str
    datum: date

    def __str__(self) -> str:
        return (
            f"#{self.azonosito} | {self.berlo_nev} | {self.auto.get_rendszam()} | "
            f"{self.auto.get_tipus()} | {self.datum.isoformat()} | {self.auto.get_berleti_dij()} Ft"
        )


class Autokolcsonzo:
    def __init__(self, nev: str):
        if not nev.strip():
            raise ValueError("A kölcsönző neve nem lehet üres.")
        self.__nev = nev.strip()
        self.__autok: List[Auto] = []
        self.__berlesek: List[Berles] = []
        self.__kovetkezo_azonosito = 1

    def get_nev(self) -> str:
        return self.__nev

    def auto_hozzaadasa(self, auto: Auto) -> None:
        if self._keres_auto(auto.get_rendszam()) is not None:
            raise ValueError("Már létezik autó ezzel a rendszámmal.")
        self.__autok.append(auto)

    def berles_rogzitese(self, rendszam: str, berlo_nev: str, datum_str: str) -> int:
        self._ervenyes_rendszam_formatum(rendszam)
        datum = self._ervenyes_datum(datum_str)
        auto = self._keres_auto(rendszam)

        if auto is None:
            raise ValueError("Nincs ilyen rendszámú autó a rendszerben.")
        if not berlo_nev.strip():
            raise ValueError("A bérlő neve nem lehet üres.")
        if self._auto_foglalt(auto, datum):
            raise ValueError("Az autó erre a napra már foglalt.")

        berles = Berles(self.__kovetkezo_azonosito, auto, berlo_nev.strip(), datum)
        self.__berlesek.append(berles)
        self.__kovetkezo_azonosito += 1
        return auto.get_berleti_dij()

    def berles_lemondasa(self, azonosito: int) -> None:
        for index, berles in enumerate(self.__berlesek):
            if berles.azonosito == azonosito:
                del self.__berlesek[index]
                return
        raise ValueError("Csak létező bérlés mondható le.")

    def berlesek_listazasa(self) -> List[Berles]:
        return sorted(self.__berlesek, key=lambda b: (b.datum, b.auto.get_rendszam(), b.azonosito))

    def autok_listazasa(self) -> List[Auto]:
        return list(self.__autok)

    def _keres_auto(self, rendszam: str) -> Auto | None:
        rendszam = rendszam.strip().upper()
        for auto in self.__autok:
            if auto.get_rendszam() == rendszam:
                return auto
        return None

    @staticmethod
    def _ervenyes_rendszam_formatum(rendszam: str) -> None:
        rendszam = rendszam.strip().upper()
        if not re.fullmatch(r"[A-Z]{3}-\d{3}", rendszam):
            raise ValueError("Hibás rendszámformátum. Használd ezt: ABC-123.")

    def _auto_foglalt(self, auto: Auto, datum: date) -> bool:
        return any(berles.auto.get_rendszam() == auto.get_rendszam() and berles.datum == datum for berles in self.__berlesek)

    @staticmethod
    def _ervenyes_datum(datum_str: str) -> date:
        try:
            datum = datetime.strptime(datum_str.strip(), "%Y-%m-%d").date()
        except ValueError as exc:
            raise ValueError("Hibás dátumformátum. Használd ezt: ÉÉÉÉ-HH-NN.") from exc

        if datum < date.today():
            raise ValueError("Csak mai vagy jövőbeli napra lehet bérlést rögzíteni.")
        return datum


def alap_adatok_betoltese() -> Autokolcsonzo:
    kolcsonzo = Autokolcsonzo("RapidRent Autókölcsönző")

    auto1 = Szemelyauto("ABC-123", "Toyota Corolla", 12000, 5)
    auto2 = Szemelyauto("DEF-456", "Skoda Octavia", 15000, 5)
    auto3 = Teherauto("GHI-789", "Ford Transit", 22000, 1400)

    for auto in (auto1, auto2, auto3):
        kolcsonzo.auto_hozzaadasa(auto)

    ma = date.today()
    kezdo_datumok = [ma.fromordinal(ma.toordinal() + i) for i in range(4)]
    kolcsonzo.berles_rogzitese("ABC-123", "Teszt Elek", kezdo_datumok[0].isoformat())

    return kolcsonzo


def autok_megjelenitese(kolcsonzo: Autokolcsonzo) -> None:
    print("\nElérhető autók:")
    for auto in kolcsonzo.autok_listazasa():
        print(f"- {auto}")


def berlesek_megjelenitese(kolcsonzo: Autokolcsonzo) -> None:
    berlesek = kolcsonzo.berlesek_listazasa()
    print("\nAktuális bérlések:")
    if not berlesek:
        print("Jelenleg nincs aktív bérlés.")
        return
    for berles in berlesek:
        print(f"- {berles}")


def menu() -> None:
    kolcsonzo = alap_adatok_betoltese()

    while True:
        print(f"\n=== {kolcsonzo.get_nev()} ===")
        print("1. Autók listázása")
        print("2. Autó bérlése")
        print("3. Bérlés lemondása")
        print("4. Bérlések listázása")
        print("0. Kilépés")

        valasztas = input("Válassz egy menüpontot: ").strip()

        try:
            if valasztas == "1":
                autok_megjelenitese(kolcsonzo)
            elif valasztas == "2":
                autok_megjelenitese(kolcsonzo)
                rendszam = input("Add meg a rendszámot: ")
                berlo_nev = input("Add meg a bérlő nevét: ")
                datum = input("Add meg a dátumot (ÉÉÉÉ-HH-NN): ")
                ar = kolcsonzo.berles_rogzitese(rendszam, berlo_nev, datum)
                print(f"Sikeres bérlés. Fizetendő: {ar} Ft.")
            elif valasztas == "3":
                berlesek_megjelenitese(kolcsonzo)
                azonosito = int(input("Add meg a lemondandó bérlés azonosítóját: "))
                kolcsonzo.berles_lemondasa(azonosito)
                print("A bérlés sikeresen lemondva.")
            elif valasztas == "4":
                berlesek_megjelenitese(kolcsonzo)
            elif valasztas == "0":
                print("Kilépés...")
                break
            else:
                print("Érvénytelen menüpont.")
        except ValueError as exc:
            print(f"Hiba: {exc}")
        except Exception as exc:
            print(f"Váratlan hiba történt: {exc}")


if __name__ == "__main__":
    menu()