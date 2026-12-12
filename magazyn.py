from datetime import datetime
import random
import pandas as pd

PRZYKLADOWE_TOWARY = [
    "Paleta drewniana EUR",
    "Folia stretch czarna",
    "Taśma pakowa wzmacniana",
    "Karton klapowy 60x40x40",
    "Etykieta logistyczna termiczna",
    "Narożnik ochronny tekturowy",
    "Wkład pochłaniający wilgoć",
]

KOLUMNY_HISTORII = ["czas", "dokument", "typ", "towar", "ilosc", "stan_po"]


def generuj_towary(seed: int = 42) -> pd.DataFrame:
    """Generuje powtarzalny stan początkowy magazynu jako DataFrame."""
    rng = random.Random(seed)
    wiersze = [
        {"nazwa": nazwa, "liczba": int(rng.randint(0, 25))}
        for nazwa in PRZYKLADOWE_TOWARY
    ]
    df = pd.DataFrame(wiersze, columns=["nazwa", "liczba"])
    df["nazwa"] = df["nazwa"].astype(str)
    df["liczba"] = df["liczba"].astype(int)
    return df


def utworz_historie() -> pd.DataFrame:
    """Tworzy pustą tabelę historii dokumentów magazynowych PZ / WZ w pamięci."""
    return pd.DataFrame(columns=KOLUMNY_HISTORII)


def dopisz_wpis_historii(
    historia_df: pd.DataFrame,
    dokument_nr: int,
    typ: str,
    towar: str,
    ilosc: int,
    stan_po: int,
) -> pd.DataFrame:
    """Zwraca nowy DataFrame historii z dopisanym wpisem PZ lub WZ."""
    prefiks = "PZ" if typ == "Przyjęcie" else "WZ"
    teraz = datetime.now().strftime("%H:%M:%S")
    nowy_wpis = pd.DataFrame(
        [
            {
                "czas": teraz,
                "dokument": f"{prefiks}/{dokument_nr:03d}",
                "typ": typ,
                "towar": towar,
                "ilosc": int(ilosc),
                "stan_po": int(stan_po),
            }
        ],
        columns=KOLUMNY_HISTORII,
    )
    if historia_df.empty:
        return nowy_wpis.reset_index(drop=True)
    return pd.concat([historia_df, nowy_wpis], ignore_index=True)


def przyjecie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zwiększa stan istniejącego towaru lub dopisuje nowy towar na kopii DataFrame."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba przyjmowanych sztuk musi być większa od 0.")

    nowy_df = df.copy()
    maska = nowy_df["nazwa"] == nazwa_czyszczona

    if maska.any():
        # Bezpieczne przypisanie po masce i nazwie kolumny (bez przypisań łańcuchowych)
        nowy_df.loc[maska, "liczba"] = nowy_df.loc[maska, "liczba"] + int(n)
    else:
        nowy_wiersz = pd.DataFrame(
            [{"nazwa": nazwa_czyszczona, "liczba": int(n)}],
            columns=["nazwa", "liczba"],
        )
        nowy_df = pd.concat([nowy_df, nowy_wiersz], ignore_index=True)

    return nowy_df


def wydanie(df: pd.DataFrame, nazwa: str, n: int) -> pd.DataFrame:
    """Zmniejsza stan towaru na kopii DataFrame; przy stanie 0 wiersz pozostaje."""
    nazwa_czyszczona = nazwa.strip()
    if not nazwa_czyszczona:
        raise ValueError("Nazwa towaru nie może być pusta.")
    if n <= 0:
        raise ValueError("Liczba wydawanych sztuk musi być większa od 0.")

    maska = df["nazwa"] == nazwa_czyszczona
    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")

    stan_obecny = int(df.loc[maska, "liczba"].iloc[0])
    if n > stan_obecny:
        raise ValueError(
            f"Za mało towaru '{nazwa_czyszczona}': dostępnych {stan_obecny} szt., próba wydania {n} szt."
        )

    nowy_df = df.copy()
    nowy_df.loc[maska, "liczba"] = stan_obecny - int(n)
    return nowy_df


def pobierz_stan_towaru(df: pd.DataFrame, nazwa: str) -> int:
    """Zwraca aktualny stan podanego towaru."""
    nazwa_czyszczona = nazwa.strip()
    maska = df["nazwa"] == nazwa_czyszczona
    if not maska.any():
        raise ValueError(f"Towar '{nazwa_czyszczona}' nie istnieje w magazynie.")
    return int(df.loc[maska, "liczba"].iloc[0])


def filtruj_towary(
    df: pd.DataFrame,
    fraza: str = "",
    tylko_niski_stan: bool = False,
    prog: int = 5,
) -> pd.DataFrame:
    """Filtruje towary po fragmencie nazwy oraz opcjonalnym progu niskiego stanu."""
    wynik = df.copy()
    fraza_czyszczona = fraza.strip().lower()

    if fraza_czyszczona:
        maska_nazwy = wynik["nazwa"].str.lower().str.contains(fraza_czyszczona, regex=False)
        wynik = wynik.loc[maska_nazwy].copy()

    if tylko_niski_stan:
        wynik = wynik.loc[wynik["liczba"] <= int(prog)].copy()

    return wynik


def towary_ponizej_progu(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Zwraca kopię wierszy, których stan jest mniejszy lub równy podanemu progowi."""
    if prog < 0:
        raise ValueError("Próg alarmowy nie może być ujemny.")
    return df.loc[df["liczba"] <= int(prog)].copy()


def oblicz_statystyki(df: pd.DataFrame, historia_df: pd.DataFrame, prog: int = 5) -> dict:
    """Zwraca podstawowe statystyki stanów magazynowych i liczby dokumentów PZ/WZ."""
    liczba_pozycji = int(len(df))
    laczna_liczba_sztuk = int(df["liczba"].sum()) if not df.empty else 0
    pozycje_zerowe = int((df["liczba"] == 0).sum()) if not df.empty else 0
    pozycje_niskie = int((df["liczba"] <= int(prog)).sum()) if not df.empty else 0

    liczba_pz = int((historia_df["typ"] == "Przyjęcie").sum()) if not historia_df.empty else 0
    liczba_wz = int((historia_df["typ"] == "Wydanie").sum()) if not historia_df.empty else 0

    return {
        "liczba_pozycji": liczba_pozycji,
        "laczna_liczba_sztuk": laczna_liczba_sztuk,
        "pozycje_zerowe": pozycje_zerowe,
        "pozycje_niskie": pozycje_niskie,
        "liczba_pz": liczba_pz,
        "liczba_wz": liczba_wz,
    }
