import streamlit as st
from pathlib import Path
from datetime import datetime
import smtplib
from email.message import EmailMessage
import csv
from datetime import time, timedelta, datetime, date
import calendar


AGENDAMENTOS_FILE = Path("agendamentos.csv")

def horarios_disponiveis(data_escolhida):
    inicio = time(9, 0)
    fim = time(18, 0)
    intervalo = timedelta(minutes=30)

    # horários possíveis
    horarios = []
    atual = datetime.combine(date.today(), inicio)
    limite = datetime.combine(date.today(), fim)

    while atual <= limite:
        horarios.append(atual.time())
        atual += intervalo

    # remover horários ocupados
    ocupados = set()
    if AGENDAMENTOS_FILE.exists():
        with open(AGENDAMENTOS_FILE, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["data"] == str(data_escolhida):
                    ocupados.add(row["hora"])

    return [h for h in horarios if h.strftime("%H:%M") not in ocupados]


# ================= CONFIGURAÇÕES =================

UPLOAD_ROOT = Path("encomendas")
UPLOAD_ROOT.mkdir(exist_ok=True)

EMAIL_ADDRESS = "marianaantunessssss@gmail.com"
EMAIL_PASSWORD = "kqap rdge uogu alhc"

PRECOS_IMPRESSAO = {
    "10x15": {"base": 0.50, "51": 0.45, "101": 0.40, "201": 0.35},
    "15x20": {"base": 0.60, "51": 0.55, "101": 0.50, "201": 0.45},
    "20x30": {"base": 0.70, "51": 0.65, "101": 0.60, "201": 0.55}
}

st.set_page_config(page_title="Foto Melvi - Figueiró dos Vinhos", layout="centered")

# ================= CSS =================

st.markdown("""
<style>
.main { background-color: #f5f5f5; }
div.stButton > button:first-child {
    background-color: #007bff;
    color: white;
    width: 100%;
}
</style>
""", unsafe_allow_html=True)

# ================= MENU =================

tabs = st.tabs([
    "Página Inicial", "Sobre nós", "Serviços",
    "Preçário", "Encomendas", "Contacte-nos", "Área Reservada"
])

# ================= PÁGINA INICIAL =================

with tabs[0]:
  # Usando largura máxima de 700 pixels (ajuste conforme quiser)
    st.image(
        "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?q=80&w=1600",
        width=700
    )  # width substitui use_container_width / use_column_width
    st.title("Foto Melvi")
    st.subheader("Figueiró dos Vinhos")
    st.info("A fotografia é a arte de congelar o tempo.")

# ================= SOBRE NÓS =================

with tabs[1]:
    st.header("Sobre nós")
    st.markdown("""
Empresa familiar com mais de **20 anos de experiência**, a fazer parte das gerações dos figueiroenses.
Casamentos, batizados e memórias para sempre.
""")
    st.write("📍 Rua Principal, Figueiró dos Vinhos")
    st.write("🕒 09h–13h | 14h–18h")

# ================= SERVIÇOS =================

with tabs[2]:
    st.header("Serviços")
    st.markdown("""
- 📸 Casamentos, Batizados e Outros Eventos
- 🏠 Estúdio fotográfico  
- 🖼️ Impressão de fotografias  
- 💾 Álbuns digitais
""")

# ================= PREÇÁRIO =================

with tabs[3]:
    st.header("Tabela de Preços")
    
    col_p1, col_p2 = st.columns(2)
    
    with col_p1:
        st.subheader("🖼️ Impressão de Fotos")
        st.markdown("""
| Tamanho | 1-50 | 51-100 | 101-200 | +200 |
|--------|------|--------|---------|------|
| 10x15 | 0,50€ | 0,45€ | 0,40€ | 0,35€ |
| 15x20 | 0,60€ | 0,55€ | 0,50€ | 0,45€ |
| 20x30 | 0,70€ | 0,65€ | 0,60€ | 0,55€ |
    """)

        st.warning("⚡ Nota: Click & Go (1h) tem uma taxa de urgência de **0,20€ por cada fotografia**")

    with col_p2:

        st.subheader("💍 Cerimónias")
 
        st.table({ "Serviço": ["Casamento", "Batizado"], 
                    "Simples": ["600 €", "450 €"], 
                    "Premium": ["900 €", "650 €"] 
        })
 
        st.caption("⚠️ Os valores já incluem a taxa legal em vigor.")

    
# ================= ENCOMENDAS =================

with tabs[4]:
    st.header("📦 Nova Encomenda")

    with st.form("encomenda"):
        c1, c2 = st.columns(2)

        with c1:
            tamanho = st.selectbox("Tamanho", PRECOS_IMPRESSAO.keys())
            entrega = st.radio("Entrega", ["Normal (3-5 dias)", "Click & Go (1h)"])
            fotos = st.file_uploader(
                "Fotografias",
                type=["jpg", "jpeg", "png"],
                accept_multiple_files=True
            )

        with c2:
            telemovel = st.text_input("Telemóvel")
            email_cliente = st.text_input("Email")

        enviar = st.form_submit_button("Submeter")

    if enviar:
        if not fotos or not email_cliente or not telemovel:
            st.error("Preencha todos os campos.")
        else:
            qtd = len(fotos)
            precos = PRECOS_IMPRESSAO[tamanho]

            if qtd <= 50:
                preco_unit = precos["base"]
            elif qtd <= 100:
                preco_unit = precos["51"]
            elif qtd <= 200:
                preco_unit = precos["101"]
            else:
                preco_unit = precos["201"]

            total = qtd * preco_unit
            if "Click & Go" in entrega:
                total += (0.2*qtd)

            pasta = UPLOAD_ROOT / f"encomenda_{datetime.now():%Y%m%d_%H%M%S}"
            pasta.mkdir()

            for f in fotos:
                with open(pasta / f.name, "wb") as out:
                    out.write(f.getbuffer())

            info = f"""
Data: {datetime.now()}
Email: {email_cliente}
Telemóvel: {telemovel}
Quantidade: {qtd}
Tamanho: {tamanho}
Entrega: {entrega}
Total: {total:.2f} €
"""
            (pasta / "info.txt").write_text(info, encoding="utf-8")

            msg = EmailMessage()
            msg["Subject"] = "Confirmação da sua encomenda - Foto Melvi"
            msg["From"] = EMAIL_ADDRESS
            msg["To"] = email_cliente
            msg.set_content(info)

            with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
                smtp.login(EMAIL_ADDRESS, EMAIL_PASSWORD)
                smtp.send_message(msg)

            st.success(f"Encomenda criada com sucesso! Total: {total:.2f} €")

# ================= CONTACTOS =================
# ================= CONTACTE-NOS =================
import streamlit as st
from datetime import date, datetime, time, timedelta
import csv
from pathlib import Path

AGENDAMENTOS_FILE = Path("agendamentos.csv")
MENSAGENS_FILE = Path("mensagens.csv")

def horarios_disponiveis(data_escolhida):
    inicio = time(9, 0)
    fim = time(17, 30)
    intervalo = timedelta(minutes=30)

    horarios = []
    atual = datetime.combine(date.today(), inicio)
    limite = datetime.combine(date.today(), fim)

    while atual <= limite:
        horarios.append(atual.time())
        atual += intervalo

    # Remover horários já ocupados
    ocupados = set()
    if AGENDAMENTOS_FILE.exists() and data_escolhida:
        with open(AGENDAMENTOS_FILE, newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row["data"] == str(data_escolhida):
                    ocupados.add(row["hora"])

    return [h for h in horarios if h.strftime("%H:%M") not in ocupados]


# ================= FORMULÁRIO =================
with tabs[5]:
    st.header("Entre em Contacto")

    with st.form("contato"):
        c1, c2 = st.columns(2)

        with c1:
            nome = st.text_input("Nome")
            email = st.text_input("Email de contacto")

            assunto = st.selectbox(
                "Assunto",
                ["Agendar Reunião", "Sessão Fotográfica", "Orçamento", "Outro"]
            )

            data = None
            hora = None

            # 🔹 Campos adicionais apenas para agendamentos
            if assunto in ["Agendar Reunião", "Sessão Fotográfica"]:
                data = st.date_input(
                    "📅 Dia pretendido",
                    min_value=date.today()
                )

                # exibir erro se fim de semana
                if data.weekday() >= 5:
                    st.error("❌ Apenas dias úteis (segunda a sexta).")

                horarios_disp = horarios_disponiveis(data)
                if horarios_disp:
                    hora = st.selectbox(
                        "⏰ Horário pretendido",
                        [h.strftime("%H:%M") for h in horarios_disp]
                    )
                else:
                    st.warning("Sem horários disponíveis neste dia.")

        with c2:
            mensagem = st.text_area("Mensagem", height=150)

        enviar = st.form_submit_button("Enviar Mensagem")

    # ================= PROCESSAMENTO =================
    if enviar:
        if not nome or not email:
            st.error("Preencha nome e email.")
        elif assunto in ["Agendar Reunião", "Sessão Fotográfica"]:
            if not data or not hora:
                st.error("Selecione dia e horário.")
            elif data.weekday() >= 5:
                st.error("A data escolhida não é um dia útil.")
            else:
                # validar se horário ainda está disponível
                horarios_validos = [h.strftime("%H:%M") for h in horarios_disponiveis(data)]
                if hora not in horarios_validos:
                    st.error("❌ Este horário já se encontra ocupado.")
                else:
                    # gravar agendamento
                    novo = not AGENDAMENTOS_FILE.exists()
                    with open(AGENDAMENTOS_FILE, "a", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        if novo:
                            writer.writerow(["data", "hora", "assunto", "nome", "email"])
                        writer.writerow([data, hora, assunto, nome, email])

                    # gravar também no arquivo de mensagens para Área Reservada
                    novo_msg = not MENSAGENS_FILE.exists()
                    with open(MENSAGENS_FILE, "a", newline="", encoding="utf-8") as f:
                        writer = csv.writer(f)
                        if novo_msg:
                            writer.writerow(["data", "hora", "assunto", "nome", "email", "mensagem"])
                        writer.writerow([data, hora, assunto, nome, email, mensagem])

                    st.success("✅ Agendamento enviado com sucesso!")

        else:
            # Orçamento / Outro
            novo_msg = not MENSAGENS_FILE.exists()
            with open(MENSAGENS_FILE, "a", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)
                if novo_msg:
                    writer.writerow(["data", "hora", "assunto", "nome", "email", "mensagem"])
                writer.writerow([datetime.now().date(), datetime.now().strftime("%H:%M"), assunto, nome, email, mensagem])

            st.success("✅ Mensagem enviada com sucesso!")



# ================= ÁREA RESERVADA =================
import streamlit as st
from pathlib import Path
import csv
import calendar
from datetime import date, datetime

# ================= ARQUIVOS DE DADOS =================
AGENDAMENTOS_FILE = Path("agendamentos.csv")
MENSAGENS_FILE = Path("mensagens.csv")
ENCOMENDAS_LIDAS_FILE = Path("encomendas_lidas.txt")
MENSAGENS_LIDAS_FILE = Path("mensagens_lidas.txt")
UPLOAD_ROOT = Path("encomendas")

# Inicializa arquivos de estado se não existirem
for f in [ENCOMENDAS_LIDAS_FILE, MENSAGENS_LIDAS_FILE]:
    if not f.exists():
        f.write_text("", encoding="utf-8")

# ================= ABA AREA RESERVADA =================
with tabs[6]:
    st.header("🔐 Área Reservada")
    senha = st.text_input("Password", type="password")

    if senha == "melvi2024":

        # ================= NOVAS ENCOMENDAS =================
        pastas = sorted([p for p in UPLOAD_ROOT.iterdir() if p.is_dir()], reverse=True)
        encomendas_lidas = ENCOMENDAS_LIDAS_FILE.read_text(encoding="utf-8").splitlines()
        novas_encomendas = [p for p in pastas if p.name not in encomendas_lidas]

        # ================= NOVAS MENSAGENS =================
        if MENSAGENS_FILE.exists():
            with open(MENSAGENS_FILE, newline="", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                mensagens = list(reader)
        else:
            mensagens = []

        mensagens_lidas = MENSAGENS_LIDAS_FILE.read_text(encoding="utf-8").splitlines()
        novas_mensagens = [m for m in mensagens if m["data"] not in mensagens_lidas]

        # ================= SUBMENUS =================
        submenus = st.tabs([
            f"📦 Encomendas ({len(novas_encomendas)})" if novas_encomendas else "📦 Encomendas",
            f"💬 Mensagens ({len(novas_mensagens)})" if novas_mensagens else "💬 Mensagens",
            "📅 Calendário"
        ])

        # ================= ENCOMENDAS =================
        with submenus[0]:
            st.subheader("📦 Encomendas")
            if not pastas:
                st.info("Ainda não existem encomendas.")
            else:
                for p in pastas:
                    with st.expander(f"📁 {p.name}"):
                        # Marca como lida
                        if p.name not in encomendas_lidas:
                            with open(ENCOMENDAS_LIDAS_FILE, "a", encoding="utf-8") as f:
                                f.write(p.name + "\n")

                        # Mostrar info.txt
                        info = p / "info.txt"
                        if info.exists():
                            try:
                                conteudo = info.read_text(encoding="utf-8")
                            except UnicodeDecodeError:
                                conteudo = info.read_text(encoding="latin-1")
                            st.text(conteudo)

                        # Mostrar imagens
                        fotos = list(p.glob("*.jpg")) + list(p.glob("*.png")) + list(p.glob("*.jpeg"))
                        if fotos:
                            cols = st.columns(4)
                            for i, foto in enumerate(fotos):
                                try:
                                    # Usando largura máxima de 700 pixels (ajuste conforme quiser)
                                    st.image(
                                        "https://images.unsplash.com/photo-1516035069371-29a1b244cc32?q=80&w=1600",
                                        width=700
                                    )  # width substitui use_container_width / use_column_width

                                    st.download_button(
                                        label="⬇️ Download",
                                        data=foto.read_bytes(),
                                        file_name=foto.name,
                                        mime="image/jpeg",
                                        key=f"download_{p.name}_{i}"
                                    )
                                except Exception as e:
                                    st.warning(f"⚠️ Não foi possível carregar a imagem {foto.name}: {e}")

        # ================= MENSAGENS =================
        with submenus[1]:
            st.subheader("💬 Mensagens Recebidas")
            if mensagens:
                for m in mensagens:
                    st.markdown(
                        f"**Data:** {m['data']}  \n"
                        f"**Hora:** {m.get('hora','')}  \n"
                        f"**Assunto:** {m['assunto']}  \n"
                        f"**Nome:** {m['nome']}  \n"
                        f"**Email:** {m['email']}  \n"
                        f"**Mensagem:** {m['mensagem']}"
                    )
                    st.markdown("---")

                # Marca todas como lidas
                MENSAGENS_LIDAS_FILE.write_text("\n".join([m["data"] for m in mensagens]), encoding="utf-8")
            else:
                st.info("Sem mensagens recebidas.")

        # ================= CALENDÁRIO =================
        with submenus[2]:
            st.subheader("📅 Agenda de Reservas")
            if AGENDAMENTOS_FILE.exists():
                with open(AGENDAMENTOS_FILE, newline="", encoding="utf-8") as f:
                    reader = csv.DictReader(f)
                    agendamentos = list(reader)

                if not agendamentos:
                    st.info("Sem reservas.")
                else:
                    # Organizar agendamentos por data
                    agendamentos_por_data = {}
                    for a in agendamentos:
                        agendamentos_por_data.setdefault(a["data"], []).append(a)

                    # Selecionar mês/ano (default = mês atual)
                    hoje = date.today()
                    ano_atual = hoje.year
                    mes_atual = hoje.month

                    anos = sorted({datetime.strptime(a["data"], "%Y-%m-%d").year for a in agendamentos} | {ano_atual})
                    ano_selecionado = st.selectbox("Ano", anos, index=anos.index(ano_atual))

                    meses = list(calendar.month_name)[1:]  # Janeiro a Dezembro
                    mes_selecionado = st.selectbox("Mês", meses, index=mes_atual-1)
                    mes_num = meses.index(mes_selecionado) + 1

                    # Cabeçalhos dias da semana (D-S-T-Q-Q-S-S)
                    dias_semana = ["D", "S", "T", "Q", "Q", "S", "S"]
                    cal = calendar.Calendar(firstweekday=6)  # Domingo como primeiro dia

                    semanas = cal.monthdayscalendar(ano_selecionado, mes_num)
                    cabecalho = "| " + " | ".join(dias_semana) + " |"
                    linha_div = "|" + " --- |" * len(dias_semana)
                    tabela_md = [cabecalho, linha_div]

                    for semana in semanas:
                        linha = []
                        for dia in semana:
                            if dia == 0:
                                linha.append(" ")
                            else:
                                data_str = f"{ano_selecionado}-{mes_num:02d}-{dia:02d}"
                                texto_celula = f"**{dia}**"

                                if data_str == hoje.strftime("%Y-%m-%d"):
                                    texto_celula = f"<span style='background-color:yellow; font-weight:bold;'>{dia}</span>"

                                if data_str in agendamentos_por_data:
                                    for ag in agendamentos_por_data[data_str]:
                                        texto_celula += f"<br>🕒 {ag['hora']} — {ag['assunto']} ({ag['nome']})"

                                linha.append(texto_celula)
                        tabela_md.append("| " + " | ".join(linha) + " |")

                    st.markdown("\n".join(tabela_md), unsafe_allow_html=True)
            else:
                st.info("Sem reservas.") 