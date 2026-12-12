import streamlit as st
from magazyn import (
    dopisz_wpis_historii,
    filtruj_towary,
    generuj_towary,
    oblicz_statystyki,
    pobierz_stan_towaru,
    przyjecie,
    utworz_historie,
    wydanie,
)

st.set_page_config(page_title="Magazyn – Etap 1 (rozbudowany)", layout="wide")
st.title("System magazynowy – Etap 1 (pamięć sesji)")
st.caption("Dane oraz historia dokumentów PZ/WZ istnieją tylko w aktywnej sesji przeglądarki.")

# Inicjalizacja stanu tylko raz na sesję
if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)

if "historia" not in st.session_state:
    st.session_state.historia = utworz_historie()

if "licznik_dokumentow" not in st.session_state:
    st.session_state.licznik_dokumentow = 1

prog_niskiego_stanu = 5

# Sekcja statystyk magazynu
statystyki = oblicz_statystyki(
    st.session_state.towary,
    st.session_state.historia,
    prog=prog_niskiego_stanu,
)

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Liczba indeksów", statystyki["liczba_pozycji"])
k2.metric("Łączna liczba sztuk", statystyki["laczna_liczba_sztuk"])
k3.metric(f"Niski stan (<= {prog_niskiego_stanu})", statystyki["pozycje_niskie"])
k4.metric("Stan zerowy (0 szt.)", statystyki["pozycje_zerowe"])
k5.metric("Dokumenty PZ / WZ", f"{statystyki['liczba_pz']} / {statystyki['liczba_wz']}")

st.divider()

# Formularz operacji magazynowych PZ / WZ
with st.form("formularz_operacji", clear_on_submit=False):
    col_towar, col_ilosc, col_typ = st.columns([3, 1, 2])
    with col_towar:
        nazwa_towaru = st.text_input(
            "Towar",
            placeholder="np. Paleta drewniana EUR lub nowy towar",
        )
    with col_ilosc:
        ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    with col_typ:
        operacja = st.selectbox("Operacja", options=["Przyjęcie", "Wydanie"])

    zatwierdz = st.form_submit_button("Wykonaj operację")

if zatwierdz:
    try:
        nazwa_czyszczona = nazwa_towaru.strip()
        ilosc_int = int(ilosc)

        if operacja == "Przyjęcie":
            nowe_towary = przyjecie(st.session_state.towary, nazwa_czyszczona, ilosc_int)
            stan_po = pobierz_stan_towaru(nowe_towary, nazwa_czyszczona)
            st.session_state.towary = nowe_towary
        else:
            nowe_towary = wydanie(st.session_state.towary, nazwa_czyszczona, ilosc_int)
            stan_po = pobierz_stan_towaru(nowe_towary, nazwa_czyszczona)
            st.session_state.towary = nowe_towary

        st.session_state.historia = dopisz_wpis_historii(
            historia_df=st.session_state.historia,
            dokument_nr=st.session_state.licznik_dokumentow,
            typ=operacja,
            towar=nazwa_czyszczona,
            ilosc=ilosc_int,
            stan_po=stan_po,
        )
        st.session_state.licznik_dokumentow += 1

        prefiks = "PZ" if operacja == "Przyjęcie" else "WZ"
        st.success(f"Zarejestrowano {prefiks}: {nazwa_czyszczona} ({ilosc_int} szt.). Nowy stan: {stan_po} szt.")
    except ValueError as exc:
        st.error(str(exc))

st.divider()

# Stan magazynu i wyszukiwarka
col_stan, col_hist = st.columns([3, 2])

with col_stan:
    st.subheader("Stan magazynu")
    col_szukaj, col_filtr = st.columns([3, 2])
    with col_szukaj:
        fraza_wyszukiwania = st.text_input(
            "Wyszukaj towar",
            placeholder="Wpisz fragment nazwy, np. paleta, folia, karton...",
        )
    with col_filtr:
        tylko_niskie = st.checkbox(f"Tylko niski stan (<= {prog_niskiego_stanu})", value=False)

    df_widok = filtruj_towary(
        st.session_state.towary,
        fraza=fraza_wyszukiwania,
        tylko_niski_stan=tylko_niskie,
        prog=prog_niskiego_stanu,
    )
    st.dataframe(df_widok, use_container_width=True, hide_index=True)

with col_hist:
    st.subheader("Historia operacji (PZ / WZ)")
    if st.session_state.historia.empty:
        st.info("Brak zarejestrowanych operacji w bieżącej sesji.")
    else:
        filtr_typu = st.selectbox(
            "Filtruj dokumenty",
            options=["Wszystkie", "Przyjęcie (PZ)", "Wydanie (WZ)"],
        )
        df_hist = st.session_state.historia.copy()
        if filtr_typu == "Przyjęcie (PZ)":
            df_hist = df_hist.loc[df_hist["typ"] == "Przyjęcie"].copy()
        elif filtr_typu == "Wydanie (WZ)":
            df_hist = df_hist.loc[df_hist["typ"] == "Wydanie"].copy()

        # Najnowsze operacje na górze tabeli
        st.dataframe(
            df_hist.iloc[::-1].reset_index(drop=True),
            use_container_width=True,
            hide_index=True,
        )
