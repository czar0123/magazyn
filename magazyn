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


def towary_ponizej_progu(df: pd.DataFrame, prog: int = 5) -> pd.DataFrame:
    """Zwraca kopię wierszy, których stan jest mniejszy lub równy podanemu progowi."""
    if prog < 0:
        raise ValueError("Próg alarmowy nie może być ujemny.")
    return df.loc[df["liczba"] <= int(prog)].copy
