import tkinter as tk
from tkinter import scrolledtext, messagebox, ttk
from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.firefox import GeckoDriverManager
import threading
import time
import random
from datetime import datetime
import json
import os
import itertools

# =====================================================
# CONFIGURAÇÕES INICIAIS
# =====================================================
ARQUIVO_CONFIG = "config_bot.json"
ARQUIVO_COMBINACOES = "combinacoes_usadas.json"

# =====================================================
# VARIÁVEIS GLOBAIS
# =====================================================
bot_ativo = False
bot_pausado = False
driver_instance = None

# =====================================================
# FUNÇÕES DE CARREGAR/SALVAR CONFIGURAÇÕES
# =====================================================
def carregar_config():
    padrao = {
        "usuario": "",
        "senha": "",
        "post_url": "https://www.instagram.com/p/",
        "palavras": [],
        "qtd_comentarios": "8"
    }
    
    if os.path.exists(ARQUIVO_CONFIG):
        try:
            with open(ARQUIVO_CONFIG, 'r', encoding='utf-8') as f:
                dados = json.load(f)
                for chave in padrao:
                    if chave not in dados:
                        dados[chave] = padrao[chave]
                return dados
        except:
            return padrao
    return padrao

def salvar_config():
    dados = {
        "usuario": entry_usuario.get().strip(),
        "senha": entry_senha.get().strip(),
        "post_url": entry_post.get().strip(),
        "palavras": list(lista_palavras.get(0, tk.END)),
        "qtd_comentarios": entry_qtd_comentarios.get().strip()
    }
    with open(ARQUIVO_CONFIG, 'w', encoding='utf-8') as f:
        json.dump(dados, f, indent=4, ensure_ascii=False)

def carregar_combinacoes_usadas():
    if os.path.exists(ARQUIVO_COMBINACOES):
        try:
            with open(ARQUIVO_COMBINACOES, 'r', encoding='utf-8') as f:
                return set(tuple(p) for p in json.load(f))
        except:
            return set()
    return set()

def salvar_combinacao_usada(palavra1, palavra2):
    usadas = carregar_combinacoes_usadas()
    usadas.add((palavra1, palavra2))
    with open(ARQUIVO_COMBINACOES, 'w', encoding='utf-8') as f:
        json.dump([list(p) for p in usadas], f, indent=4, ensure_ascii=False)

# =====================================================
# FUNÇÕES DE PERMUTAÇÃO DE PALAVRAS
# =====================================================
def gerar_permutacao_unica(palavras):
    """Gera uma permutação única de duas palavras que ainda não foi usada (ordem importa)"""
    if len(palavras) < 2:
        return None, "❌ Menos de 2 palavras na lista. Adicione mais palavras."
    
    # FORÇA RECARREGAR DO ARQUIVO TODA VEZ
    try:
        if os.path.exists(ARQUIVO_COMBINACOES):
            with open(ARQUIVO_COMBINACOES, 'r', encoding='utf-8') as f:
                usadas = set(tuple(p) for p in json.load(f))
        else:
            usadas = set()
    except:
        usadas = set()
    
    # Gera todas as permutações possíveis (ordem importa)
    todas_permutacoes = set()
    for p1, p2 in itertools.permutations(palavras, 2):
        todas_permutacoes.add((p1, p2))
    
    # Verifica se ainda existem permutações disponíveis
    disponiveis = todas_permutacoes - usadas
    
    if not disponiveis:
        return None, "❌ Todas as permutações possíveis já foram usadas!"
    
    # Escolhe uma permutação aleatória das disponíveis
    permutacao = random.choice(list(disponiveis))
    return permutacao, None

# =====================================================
# FUNÇÕES DO BOT
# =====================================================
def log_message(msg):
    timestamp = datetime.now().strftime("%H:%M:%S")
    texto_log.insert(tk.END, f"[{timestamp}] {msg}\n")
    texto_log.see(tk.END)
    janela.update()

def iniciar_driver():
    service = Service(GeckoDriverManager().install())
    options = Options()
    
    options.set_preference("privacy.resistFingerprinting", True)
    options.set_preference("webgl.disabled", True)
    options.add_argument("--window-size=1366,768")
    options.set_preference("dom.disable_beforeunload", True)
    options.set_preference("dom.disable_open_during_load", True)
    options.set_preference("dom.popup_maximum", 0)
    
    return webdriver.Firefox(service=service, options=options)

def movimentacao_humana(driver, elemento):
    acao = ActionChains(driver)
    x_offset = random.randint(-30, 30)
    y_offset = random.randint(-15, 15)
    acao.move_to_element_with_offset(elemento, x_offset, y_offset)
    acao.perform()
    time.sleep(random.uniform(0.1, 0.2))
    acao.move_to_element(elemento)
    acao.perform()
    time.sleep(0.1)
    acao.click()
    acao.perform()

def login_instagram(driver, usuario, senha):
    try:
        log_message("Acessando página de login...")
        driver.get("https://www.instagram.com/accounts/login/")
        time.sleep(2)
        
        try:
            WebDriverWait(driver, 3).until(EC.alert_is_present())
            alerta = driver.switch_to.alert
            alerta.dismiss()
            time.sleep(2)
        except:
            pass
        
        campo_user = WebDriverWait(driver, 5).until(
            EC.presence_of_element_located((By.NAME, "email"))
        )
        campo_pass = driver.find_element(By.NAME, "pass")
        
        movimentacao_humana(driver, campo_user)
        campo_user.clear()
        for letra in usuario:
            campo_user.send_keys(letra)
            time.sleep(random.uniform(0.03, 0.07))
        
        time.sleep(0.5)
        
        movimentacao_humana(driver, campo_pass)
        campo_pass.clear()
        for letra in senha:
            campo_pass.send_keys(letra)
            time.sleep(random.uniform(0.03, 0.07))
        
        campo_pass.send_keys(Keys.RETURN)
        time.sleep(5)
        
        # Tela "Continuar"
        try:
            botoes_continuar = [
                "//div[contains(text(), 'Continuar')]",
                "//button[contains(text(), 'Continuar')]",
                "//div[contains(text(), 'Continue')]",
                "//button[contains(text(), 'Continue')]"
            ]
            for xpath in botoes_continuar:
                try:
                    botao = WebDriverWait(driver, 2).until(
                        EC.element_to_be_clickable((By.XPATH, xpath))
                    )
                    log_message("📌 Clicando em Continuar...")
                    movimentacao_humana(driver, botao)
                    time.sleep(2)
                    break
                except:
                    continue
        except:
            pass
        
        try:
            botoes = [
                "//div[contains(text(), 'Agora não')]",
                "//button[contains(text(), 'Not now')]"
            ]
            for xpath in botoes:
                try:
                    botao = WebDriverWait(driver, 2).until(
                        EC.element_to_be_clickable((By.XPATH, xpath))
                    )
                    movimentacao_humana(driver, botao)
                    time.sleep(1)
                    break
                except:
                    continue
        except:
            pass
        
        log_message(f"✅ Login OK: {usuario}")
        return True
        
    except Exception as e:
        log_message(f"❌ Erro no login: {e}")
        return False
def comentar_no_post(driver, frase):
    """Comenta no post – SEM ROLAGEM"""
    if not hasattr(comentar_no_post, "pagina_carregada"):
        comentar_no_post.pagina_carregada = False
        comentar_no_post.driver_atual = None

    try:
        post_url = entry_post.get().strip()
        if not post_url:
            log_message("❌ URL do post vazia!")
            return False
        
        if comentar_no_post.driver_atual != id(driver):
            comentar_no_post.pagina_carregada = False
            comentar_no_post.driver_atual = id(driver)
        
        if not comentar_no_post.pagina_carregada:
            log_message(f"📌 Carregando página do post...")
            driver.get(post_url)
            time.sleep(5)
            comentar_no_post.pagina_carregada = True
            log_message("✅ Página carregada.")
        else:
            time.sleep(random.uniform(2, 3))

        tentativas = 0
        while tentativas < 3:
            try:
                caixa = WebDriverWait(driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, 
                        "textarea[placeholder*='comentário'], textarea[placeholder*='comment'], textarea[placeholder*='Comentário']"))
                )
                
                driver.execute_script("arguments[0].scrollIntoView({block: 'center', behavior: 'smooth'});", caixa)
                time.sleep(1)
                
                movimentacao_humana(driver, caixa)
                time.sleep(0.5)
                
                caixa.clear()
                for letra in frase:
                    caixa.send_keys(letra)
                    time.sleep(random.uniform(0.02, 0.04))
                
                time.sleep(0.5)
                caixa.send_keys(Keys.CONTROL, Keys.ENTER)
                time.sleep(2)
                
                return True
                
            except Exception as e:
                tentativas += 1
                if tentativas < 3:
                    log_message(f"⚠️ Tentativa {tentativas} falhou. Tentando novamente...")
                    time.sleep(2)
                else:
                    log_message(f"❌ Todas as tentativas falharam: {e}")
                    comentar_no_post.pagina_carregada = False
                    return False
        
        return False
        
    except Exception as e:
        log_message(f"❌ Erro ao comentar: {e}")
        comentar_no_post.pagina_carregada = False
        return False
    
def executar_bot():
    global bot_ativo, bot_pausado, driver_instance
    
    usuario = entry_usuario.get().strip()
    senha = entry_senha.get().strip()
    post_url = entry_post.get().strip()
    
    if not usuario or not senha:
        log_message("❌ Usuário ou senha vazios!")
        bot_ativo = False
        btn_iniciar.config(state=tk.NORMAL)
        return
    
    if not post_url:
        log_message("❌ URL do post vazia!")
        bot_ativo = False
        btn_iniciar.config(state=tk.NORMAL)
        return
    
    palavras = list(lista_palavras.get(0, tk.END))
    if len(palavras) < 2:
        log_message("❌ Adicione pelo menos 2 palavras!")
        bot_ativo = False
        btn_iniciar.config(state=tk.NORMAL)
        return

    try:
        valor = entry_qtd_comentarios.get().strip()
        valor = valor.replace(',', '.')
        comentarios_por_conta = int(float(valor))
        if comentarios_por_conta < 1:
            comentarios_por_conta = 1
    except:
        comentarios_por_conta = 8
        log_message("⚠️ Valor inválido. Usando 8 comentários")
    
    salvar_config()
    
    # Calcula total de permutações
    total_permutacoes = len(palavras) * (len(palavras) - 1)
    
    try:
        if os.path.exists(ARQUIVO_COMBINACOES):
            with open(ARQUIVO_COMBINACOES, 'r', encoding='utf-8') as f:
                usadas = set(tuple(p) for p in json.load(f))
        else:
            usadas = set()
    except:
        usadas = set()
    
    restantes = total_permutacoes - len(usadas)
    
    log_message("=" * 50)
    log_message("🤖 BOT INICIADO - MODO NORMAL")
    log_message(f"📌 Post: {post_url}")
    log_message(f"📊 Comentários: {comentarios_por_conta}")
    log_message(f"📝 {len(palavras)} palavras → {total_permutacoes} permutações")
    log_message(f"💾 Já usadas: {len(usadas)} | Restantes: {restantes}")
    log_message("=" * 50)
    
    if restantes == 0:
        log_message("❌ Todas as permutações já foram usadas! Resete ou adicione palavras.")
        bot_ativo = False
        btn_iniciar.config(state=tk.NORMAL)
        return
    
    total_comentarios = 0
    comentarios_feitos = 0
    
    try:
        driver_instance = iniciar_driver()
        driver = driver_instance
        
        # LOGIN NORMAL (SEM COOKIES)
        if not login_instagram(driver, usuario, senha):
            log_message("❌ Falha no login.")
            driver.quit()
            bot_ativo = False
            btn_iniciar.config(state=tk.NORMAL)
            return
        
        status_label.config(text=f"Rodando: {usuario}")
        janela.update()
        
        while comentarios_feitos < comentarios_por_conta and bot_ativo and not bot_pausado:
            permutacao, erro = gerar_permutacao_unica(palavras)
            
            if erro:
                log_message(erro)
                break
            
            palavra1, palavra2 = permutacao
            frase = f"{palavra1} {palavra2}"
            
            log_message(f"Comentário {comentarios_feitos+1}/{comentarios_por_conta}: '{frase}'")
            
            if comentar_no_post(driver, frase):
                total_comentarios += 1
                comentarios_feitos += 1
                salvar_combinacao_usada(palavra1, palavra2)
                log_message(f"✅ Feito! Total: {total_comentarios}")
                
                # Recalcula restantes
                try:
                    with open(ARQUIVO_COMBINACOES, 'r', encoding='utf-8') as f:
                        usadas_agora = set(tuple(p) for p in json.load(f))
                    restantes_agora = total_permutacoes - len(usadas_agora)
                    log_message(f"📊 Permutações restantes: {restantes_agora}")
                except:
                    pass
            else:
                log_message("❌ Falha no comentário")
                break
            
            if comentarios_feitos < comentarios_por_conta and bot_ativo and not bot_pausado:
                intervalo = random.uniform(0.5, 1)
                log_message(f"⏱️ Aguardando {intervalo:.1f}s...")
                time.sleep(intervalo)
        
        driver.quit()
        driver_instance = None
        
    except Exception as e:
        log_message(f"❌ Erro geral: {e}")
        if driver_instance:
            driver_instance.quit()
    
    log_message(f"\n🏁 FINALIZADO! Total: {total_comentarios}")
    status_label.config(text="Parado")
    bot_ativo = False
    btn_iniciar.config(state=tk.NORMAL)
    btn_parar.config(state=tk.DISABLED)
    btn_pausar.config(state=tk.DISABLED)

# =====================================================
# FUNÇÕES DA INTERFACE
# =====================================================
def iniciar_bot():
    global bot_ativo, bot_thread
    if bot_ativo:
        messagebox.showwarning("Aviso", "Bot já está rodando!")
        return
    
    bot_ativo = True
    bot_pausado = False
    bot_thread = threading.Thread(target=executar_bot, daemon=True)
    bot_thread.start()
    btn_iniciar.config(state=tk.DISABLED)
    btn_parar.config(state=tk.NORMAL)
    btn_pausar.config(state=tk.NORMAL)

def parar_bot():
    global bot_ativo
    bot_ativo = False
    log_message("⏹️ Parando bot...")

def pausar_bot():
    global bot_pausado
    bot_pausado = not bot_pausado
    btn_pausar.config(text="▶️ RESUMIR" if bot_pausado else "⏸️ PAUSAR")
    log_message("⏸️ Bot pausado" if bot_pausado else "▶️ Bot resumido")

def adicionar_palavra():
    palavra = entry_palavra.get().strip().lower()
    if palavra:
        palavras_existentes = [p.lower() for p in lista_palavras.get(0, tk.END)]
        if palavra.lower() not in palavras_existentes:
            lista_palavras.insert(tk.END, palavra)
            entry_palavra.delete(0, tk.END)
            atualizar_contador_palavras()
            salvar_config()
        else:
            messagebox.showwarning("Aviso", f"Palavra '{palavra}' já existe!")

def remover_palavra():
    selecionado = lista_palavras.curselection()
    if selecionado:
        lista_palavras.delete(selecionado[0])
        atualizar_contador_palavras()
        salvar_config()

def atualizar_contador_palavras():
    qtd = lista_palavras.size()
    label_qtd_palavras.config(text=f"Palavras: {qtd}")
    if qtd >= 2:
        label_qtd_palavras.config(fg="green")
        permutacoes = qtd * (qtd - 1)
        label_permutacoes.config(text=f"Permutações: {permutacoes}")
    else:
        label_qtd_palavras.config(fg="red")
        label_permutacoes.config(text="Permutações: 0")

def limpar_log():
    texto_log.delete(1.0, tk.END)

def salvar_campos():
    salvar_config()
    log_message("💾 Configurações salvas!")

def resetar_permutacoes():
    if messagebox.askyesno("Confirmar", "Resetar todas as permutações?"):
        if os.path.exists(ARQUIVO_COMBINACOES):
            os.remove(ARQUIVO_COMBINACOES)
        log_message("🔄 Permutações resetadas!")
        atualizar_contador_palavras()

# =====================================================
# CRIA A JANELA
# =====================================================
janela = tk.Tk()
janela.title("🤖 Bot Instagram - Modo Normal")
janela.geometry("900x800")
janela.resizable(True, True)

config = carregar_config()

# =====================================================
# FRAME LOGIN
# =====================================================
frame_login = tk.LabelFrame(janela, text="🔐 Login Instagram", padx=10, pady=10)
frame_login.pack(fill=tk.X, padx=10, pady=5)

tk.Label(frame_login, text="Usuário:").grid(row=0, column=0, sticky=tk.W, pady=2)
entry_usuario = tk.Entry(frame_login, width=40)
entry_usuario.grid(row=0, column=1, sticky=tk.W, padx=5, pady=2)
entry_usuario.insert(0, config.get("usuario", ""))

tk.Label(frame_login, text="Senha:").grid(row=1, column=0, sticky=tk.W, pady=2)
entry_senha = tk.Entry(frame_login, width=40, show="*")
entry_senha.grid(row=1, column=1, sticky=tk.W, padx=5, pady=2)
entry_senha.insert(0, config.get("senha", ""))

btn_salvar = tk.Button(frame_login, text="💾 SALVAR LOGIN", command=salvar_campos, bg="blue", fg="white")
btn_salvar.grid(row=2, column=1, sticky=tk.W, padx=5, pady=5)

# =====================================================
# FRAME POST
# =====================================================
frame_post = tk.LabelFrame(janela, text="📌 Link do Post", padx=10, pady=10)
frame_post.pack(fill=tk.X, padx=10, pady=5)

tk.Label(frame_post, text="URL:").pack(side=tk.LEFT)
entry_post = tk.Entry(frame_post, width=70)
entry_post.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
entry_post.insert(0, config.get("post_url", ""))

# =====================================================
# FRAME PALAVRAS
# =====================================================
frame_palavras = tk.LabelFrame(janela, text="📝 Palavras para Permutação", padx=10, pady=10)
frame_palavras.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

frame_add = tk.Frame(frame_palavras)
frame_add.pack(fill=tk.X, pady=5)

entry_palavra = tk.Entry(frame_add, width=60)
entry_palavra.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)

btn_add = tk.Button(frame_add, text="➕ ADICIONAR", command=adicionar_palavra, bg="green", fg="white")
btn_add.pack(side=tk.LEFT, padx=2)

btn_remove = tk.Button(frame_add, text="➖ REMOVER", command=remover_palavra, bg="red", fg="white")
btn_remove.pack(side=tk.LEFT, padx=2)

frame_lista = tk.Frame(frame_palavras)
frame_lista.pack(fill=tk.BOTH, expand=True, pady=5)

scrollbar = tk.Scrollbar(frame_lista)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

lista_palavras = tk.Listbox(frame_lista, yscrollcommand=scrollbar.set, height=6)
lista_palavras.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.config(command=lista_palavras.yview)

for palavra in config.get("palavras", []):
    lista_palavras.insert(tk.END, palavra)

frame_contadores = tk.Frame(frame_palavras)
frame_contadores.pack(fill=tk.X, pady=5)

label_qtd_palavras = tk.Label(frame_contadores, text=f"Palavras: {lista_palavras.size()}", font=("Arial", 10, "bold"))
label_qtd_palavras.pack(side=tk.LEFT, padx=5)

label_permutacoes = tk.Label(frame_contadores, text="", font=("Arial", 10))
label_permutacoes.pack(side=tk.LEFT, padx=5)
atualizar_contador_palavras()

# =====================================================
# FRAME CONFIGURAÇÕES
# =====================================================
frame_config = tk.LabelFrame(janela, text="⚙️ Configurações", padx=10, pady=10)
frame_config.pack(fill=tk.X, padx=10, pady=5)

tk.Label(frame_config, text="Comentários:").pack(side=tk.LEFT, padx=5)
entry_qtd_comentarios = tk.Entry(frame_config, width=10)
entry_qtd_comentarios.pack(side=tk.LEFT, padx=5)
entry_qtd_comentarios.insert(0, config.get("qtd_comentarios", "8"))

btn_reset = tk.Button(frame_config, text="🔄 RESETAR PERMUTAÇÕES", command=resetar_permutacoes, bg="purple", fg="white")
btn_reset.pack(side=tk.RIGHT, padx=5)

# =====================================================
# FRAME CONTROLE
# =====================================================
frame_controle = tk.Frame(janela, pady=10)
frame_controle.pack(fill=tk.X, padx=10)

btn_iniciar = tk.Button(frame_controle, text="▶️ INICIAR", command=iniciar_bot, bg="green", fg="white", width=12)
btn_iniciar.pack(side=tk.LEFT, padx=5)

btn_parar = tk.Button(frame_controle, text="⏹️ PARAR", command=parar_bot, bg="red", fg="white", width=12, state=tk.DISABLED)
btn_parar.pack(side=tk.LEFT, padx=5)

btn_pausar = tk.Button(frame_controle, text="⏸️ PAUSAR", command=pausar_bot, bg="orange", fg="white", width=12, state=tk.DISABLED)
btn_pausar.pack(side=tk.LEFT, padx=5)

btn_limpar = tk.Button(frame_controle, text="🧹 LIMPAR", command=limpar_log, width=12)
btn_limpar.pack(side=tk.RIGHT, padx=5)

# =====================================================
# STATUS
# =====================================================
frame_status = tk.Frame(janela, pady=5)
frame_status.pack(fill=tk.X, padx=10)

tk.Label(frame_status, text="Status:", font=("Arial", 10, "bold")).pack(side=tk.LEFT)
status_label = tk.Label(frame_status, text="Parado", fg="gray")
status_label.pack(side=tk.LEFT, padx=5)

# =====================================================
# LOG
# =====================================================
frame_log = tk.LabelFrame(janela, text="📋 LOG", padx=10, pady=10)
frame_log.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

texto_log = scrolledtext.ScrolledText(frame_log, height=10, font=("Consolas", 9))
texto_log.pack(fill=tk.BOTH, expand=True)

# =====================================================
# INÍCIO
# =====================================================
log_message("✅ Modo Normal - Sem cookies")
log_message("✅ Interface carregada")
log_message("▶️ Configure e clique em INICIAR")

janela.mainloop()