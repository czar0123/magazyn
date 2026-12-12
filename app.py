import streamlit as st
from magazyn import generuj_towary, przyjecie, wydanie, towary_ponizej_progu

st.set_page_config(page_title="Magazyn – Etap 1", layout="centered")
st.title("System magazynowy (Etap 1 – pamięć sesji)")

# Generowanie danych tylko raz na aktywną sesję użytkownika
if "towary" not in st.session_state:
    st.session_state.towary = generuj_towary(seed=42)

df_towary = st.session_state.towary

# Formularz operacji magazynowych
with st.form("formularz_operacji", clear_on_submit=False):
    nazwa_towaru = st.text_input("Towar", placeholder="np. Paleta drewniana EUR lub nowy towar")
    ilosc = st.number_input("Ilość", min_value=1, step=1, value=1)
    operacja = st.selectbox("Operacja", options=["Przyjęcie", "Wydanie"])
    zatwierdz = st.form_submit_button("Wykonaj operację")

if zatwierdz:
    try:
        if operacja == "Przyjęcie":
            st.session_state.towary = przyjecie(df_towary, nazwa_towaru, int(ilosc))
            st.success(f"Przyjęto {int(ilosc)} szt. towaru: {nazwa_towaru.strip()}")
        else:
            st.session_state.towary = wydanie(df_towary, nazwa_towaru, int(ilosc))
            st.success(f"Wydano {int(ilosc)} szt. towaru: {nazwa_towaru.strip()}")
    except ValueError as exc:
        st.error(str(exc))

# Aktualny stan magazynu
st.subheader("Stan magazynu")
st.dataframe(st.session_state.towary, use_container_width=True, hide_index=True)

# Dodatkowa funkcja: towary wymagające uwagi (stan <= 5)
st.subheader("Towary na niskim stanie (liczba <= 5)")
st.dataframe(towary_ponizej_progu(st.session_state.towary, prog=5), use_container_width=True, hide_index=True)
