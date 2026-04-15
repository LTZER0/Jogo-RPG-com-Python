import random
import sqlite3

# ==============================================================================
# BLOCO 0: BANCO DE DADOS E RANKING
# ==============================================================================
def inicializar_banco():
    conn = sqlite3.connect('ranking_rpg.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS ranking (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT,
            classe TEXT,
            nivel INTEGER,
            score INTEGER
        )
    ''')
    conn.commit()
    conn.close()

def salvar_pontuacao(nome, classe, nivel, score):
    conn = sqlite3.connect('ranking_rpg.db')
    cursor = conn.cursor()
    cursor.execute('INSERT INTO ranking (nome, classe, nivel, score) VALUES (?, ?, ?, ?)', 
                   (nome, classe, nivel, score))
    conn.commit()
    conn.close()
    print("✅ Pontuação salva com sucesso!")

def exibir_ranking():
    conn = sqlite3.connect('ranking_rpg.db')
    cursor = conn.cursor()
    # Pega os top 5 melhores scores
    cursor.execute('SELECT nome, classe, nivel, score FROM ranking ORDER BY score DESC LIMIT 5')
    jogadores = cursor.fetchall()
    conn.close()

    print("\n" + "🏆" * 15)
    print("     HALL DA FAMA (TOP 5)")
    print("🏆" * 15)
    print(f"{'NOME':<15} | {'CLASSE':<10} | {'NÍVEL':<5} | {'SCORE':<10}")
    print("-" * 50)
    for jogador in jogadores:
        print(f"{jogador[0]:<15} | {jogador[1]:<10} | {jogador[2]:<5} | {jogador[3]:<10}")
    print("-" * 50)

inicializar_banco()

# ==============================================================================
# BLOCO 1: CONFIGURAÇÕES INICIAIS E VARIÁVEIS
# ==============================================================================
print("\n--- INÍCIO DA AVENTURA ---")
Nome = input('Insira seu nome: ')

# Status do Player
nivel = 1
xp = 0
prox_nivel_xp = 10
pocao = 0 
cooldown_descanso = 1 

# Estatisticas finais
monstros_matados = 0
turnos_sobrevividos = 0

# Status Base 
vida_max = 10 + random.randint(-2, 2) 
mana_max = 10 + random.randint(-2, 2)
dano = 1 + random.randint(0, 1)
danomagico = 1 + random.randint(0, 1)

# Escolha de Classe
classe = input('Escolha sua classe (guerreiro / mago): ').lower()

if classe == 'mago':
    print("Você sente a magia fluindo... (+Mana, +Dano Mágico)")
    vida_max -= random.randint(1, 6)
    mana_max += random.randint(1, 6)
    danomagico += random.randint(1, 6)
elif classe == 'guerreiro':
    print("Você empunha sua arma com força... (+Vida, +Dano Físico)")
    vida_max += random.randint(1, 6)
    mana_max -= random.randint(1, 6)
    dano += random.randint(1, 6)
else:
    classe = 'via'
    print("Classe desconhecida! Você é apenas um viajante comum.")

# Correcoes de segurança
if dano < 1: dano = 1
if danomagico < 1: danomagico = 1
if mana_max < 0: mana_max = 0

vida = vida_max
mana = mana_max

print(f"\nBem-vindo, {Nome}! Sua jornada começa no Nível {nivel}.")
print(f"Status Iniciais: Vida {vida}/{vida_max} | Mana {mana}/{mana_max} | Dano {dano} | Magia {danomagico}")

# Listas de Nomes
NomesGoblins = ["Sangrenox", "Umbrafang", "Grimskull", "Vorath", "Dreadmoor", "Zorath", "Krag'morn"]
NomesCobras = ["Naja", "Cascavel", "Víbora", "Sucuri", "Serpente", "Basilisco", "Python"]

# ==============================================================================
# BLOCO 2: FUNÇÕES DO JOGO
# ==============================================================================

def D20_iniciativa():
    return random.randint(1, 20)

def d20_fuga():
    return random.randint(1, 20)

def criar_goblin():
    fator = nivel 
    return {
        "nome": f'Goblin {random.choice(NomesGoblins)}',
        "vida": random.randint(6, 12) * fator,
        "dano": random.randint(1, 3) * fator,
        "iniciativa": random.randint(1, 10) + (nivel // 2),
        "velocidade": random.randint(1, 10),
        "xp_drop": random.randint(5, 10) * fator 
    }

def criar_cobra():
    fator = nivel
    return {
        "nome": f'Cobra {random.choice(NomesCobras)}',
        "vida": random.randint(3, 7) * fator,   
        "dano": random.randint(3, 6) * fator,   
        "iniciativa": random.randint(5, 15) + (nivel // 2),
        "velocidade": random.randint(5, 15),
        "xp_drop": random.randint(5, 10) * fator 
    }

def verificar_levelup():
    global nivel, xp, prox_nivel_xp, vida_max, vida, mana_max, mana, dano, danomagico
    
    while xp >= prox_nivel_xp:
        nivel += 1
        xp -= prox_nivel_xp
        prox_nivel_xp = int(prox_nivel_xp * 1.5)
        
        aumento_vida = random.randint(1, 6)
        aumento_mana = random.randint(1, 6)
        
        vida_max += aumento_vida
        mana_max += aumento_mana
        vida = vida_max 
        mana = mana_max
        
        print("\n" + "="*45)
        print(f"🌟 LEVEL UP! VOCÊ SUBIU PARA O NÍVEL {nivel}! 🌟")
        
        up_dano = 0
        up_magico = 0

        if classe == 'guerreiro':
            up_dano = random.randint(1, 3)
        elif classe == 'mago':
            up_magico = random.randint(1, 3)
        else:
            up_dano = random.randint(1, 10)
            up_magico = random.randint(1, 10)

        dano += up_dano
        danomagico += up_magico

        print(f"Bônus: +{aumento_vida} HP | +{aumento_mana} Mana | +{up_dano} Dano | +{up_magico} Magia")
        print("="*45 + "\n")

# ==============================================================================
# BLOCO 3: LOOP PRINCIPAL
# ==============================================================================

while vida > 0:
    print("\n------------------------------------------------")
    print(f"NÍVEL {nivel} | XP: {xp}/{prox_nivel_xp} | Monstros Matados: {monstros_matados}")
    print(f"Status: Vida {vida}/{vida_max} | Mana {mana}/{mana_max} | Poções: {pocao}")
    
    msg_descanso = "DISPONÍVEL" if cooldown_descanso == 0 else f"Aguarde {cooldown_descanso} turnos"
    
    comando = input(f"O que deseja fazer? (EXPLORAR / DESCANSAR [{msg_descanso}] / SAIR): ").lower()

    if comando == 'sair':
        print("\nVocê decidiu parar por hoje.")
        break

    elif comando == 'descansar':
        if cooldown_descanso > 0:
            print(f"🚫 Você não está cansado ainda! Explore mais {cooldown_descanso} vezes antes de descansar.")
        else:
            cura_base = random.randint(1, 6) 
            bonus_nivel = random.randint(0, nivel * 2)
            cura_total = cura_base + bonus_nivel
            recup_mana = random.randint(2, 6) + (nivel // 2)
            
            vida += cura_total
            mana += recup_mana
            
            if vida > vida_max: vida = vida_max
            if mana > mana_max: mana = mana_max
            
            print(f"💤 Você montou acampamento... Recuperou {cura_total} HP e {recup_mana} Mana.")
            cooldown_descanso = 3 
        continue

    elif comando == 'explorar':
        caminho = input("Escolha o caminho (pedra / terra): ").lower()
        
        if cooldown_descanso > 0:
            cooldown_descanso -= 1
        
        inimigo_atual = None
        chance_de_encontro = random.randint(1, 100)
        
        if caminho == 'pedra':
            if chance_de_encontro <= 50:
                inimigo_atual = criar_goblin()
                print(f"\n👹 Nas rochas você encontra um {inimigo_atual['nome']}!")
            else:
                print("\nAs pedras estavam vazias.")
                if random.randint(1, 10) > 7:
                    print("✨ Você achou uma poção perdida!")
                    pocao += 1

        elif caminho == 'terra':
            if chance_de_encontro <= 50:
                inimigo_atual = criar_cobra()
                print(f"\n🐍 Na terra, uma {inimigo_atual['nome']} salta em você!")
            else:
                print("\nO caminho de terra estava calmo.")
                if random.randint(1, 10) > 7:
                    print("✨ Você desenterrou uma poção!")
                    pocao += 1
        
        if not inimigo_atual:
            continue

        # --- COMBATE ---
        Combate = True
        while Combate and vida > 0:
            print(f"\n[COMBATE] Você ({vida}/{vida_max} HP | {mana}/{mana_max} MP) vs {inimigo_atual['nome']} ({inimigo_atual['vida']} HP)")
            
            minha_iniciativa = D20_iniciativa() + (nivel // 2) + random.randint(-2, 2)
            iniciativa_inimigo = inimigo_atual['iniciativa'] + random.randint(-2, 2)
            
            # SEU TURNO
            if minha_iniciativa >= iniciativa_inimigo:
                print(f">> Você age primeiro! (Ini: {minha_iniciativa})")
                acao = input("Ação (ATACAR / MAGIA / POCAO / FUGIR): ").lower()
                
                if acao == 'atacar':
                    base_dmg = dano if classe == 'guerreiro' else danomagico
                    variacao = random.randint(-1, 2)
                    dmg_final = base_dmg + variacao
                    if dmg_final < 1: dmg_final = 1
                    
                    inimigo_atual['vida'] -= dmg_final
                    print(f"⚔️ Você causou {dmg_final} de dano!")
                
                elif acao == 'magia':
                    custo_mana = 3
                    if mana >= custo_mana:
                        if classe == 'guerreiro':
                            print("Guerreiro não usa magia! Você perdeu a ação.")
                        else:
                            mana -= custo_mana
                            if classe == 'mago':
                                dano_spell = (danomagico * 2) + random.randint(1, 6)
                                nome_spell = "BOLA DE FOGO"
                            else: # Aventureiro
                                dano_spell = dano + random.randint(4, 10)
                                nome_spell = "Pedra na Cara"
                            
                            inimigo_atual['vida'] -= dano_spell
                            print(f"🔥 Você usou {nome_spell}! Causou incríveis {dano_spell} de dano!")
                    else:
                        print("💧 Sem Mana suficiente (Precisa de 3)!")

                elif acao == 'pocao':
                    if pocao > 0:
                        recup = random.randint(1, 8) + (nivel * random.randint(1, 3))
                        vida += recup
                        if vida > vida_max: vida = vida_max
                        pocao -= 1
                        print(f"🧪 Glup! Recuperou {recup} HP.")
                    else: print("🎒 Sem poções!")
                
                elif acao == 'fugir':
                    if d20_fuga() + nivel > inimigo_atual['velocidade']:
                        print("💨 Fugiu com sucesso!")
                        Combate = False
                        break
                    else: print("🚫 Tropeçou! Falha na fuga!")

                if inimigo_atual['vida'] <= 0:
                    print(f"\n💀 {inimigo_atual['nome']} DERROTADO!")
                    xp += inimigo_atual['xp_drop']
                    monstros_matados += 1 
                    print(f"+{inimigo_atual['xp_drop']} XP ganho.")
                    verificar_levelup() 
                    Combate = False
                    break
                
                # Turno Inimigo (Contra-ataque)
                print(f">> {inimigo_atual['nome']} ataca!")
                dano_monstro = inimigo_atual['dano'] + random.randint(-1, 2)
                if dano_monstro < 0: dano_monstro = 0
                vida -= dano_monstro
                print(f"Você tomou {dano_monstro} de dano!")

            # TURNO INIMIGO
            else:
                print(f">> {inimigo_atual['nome']} foi mais rápido! (Ini: {iniciativa_inimigo})")
                dano_monstro = inimigo_atual['dano'] + random.randint(-1, 2)
                if dano_monstro < 0: dano_monstro = 0
                vida -= dano_monstro
                print(f"Você tomou {dano_monstro} de dano!")
                
                if vida <= 0: break 

                acao = input("Sua vez (ATACAR / MAGIA / POCAO / FUGIR): ").lower()
                
                if acao == 'atacar':
                    base_dmg = dano if classe == 'guerreiro' else danomagico
                    variacao = random.randint(-1, 2)
                    dmg_final = base_dmg + variacao
                    if dmg_final < 1: dmg_final = 1
                    inimigo_atual['vida'] -= dmg_final
                    print(f"⚔️ Você revidou com {dmg_final} de dano!")
                
                elif acao == 'magia':
                    custo_mana = 3
                    if mana >= custo_mana:
                        if classe == 'guerreiro':
                            print("Guerreiro não usa magia! Você perdeu a ação.")
                        else:
                            mana -= custo_mana
                            if classe == 'mago':
                                dano_spell = (danomagico * 2) + random.randint(2, 6)
                                print(f"🔥 BOLA DE FOGO! Causou {dano_spell} de dano!")
                            else:
                                dano_spell = dano + random.randint(4, 10)
                                print(f"Pedrada! Causou {dano_spell} de dano!")
                            inimigo_atual['vida'] -= dano_spell
                    else:
                        print("💧 Sem Mana!")

                elif acao == 'pocao':
                    if pocao > 0:
                        recup = random.randint(1, 8) + (nivel * random.randint(1, 3))
                        vida += recup
                        if vida > vida_max: vida = vida_max
                        pocao -= 1
                        print(f"🧪 Usou poção e recuperou {recup} HP.")
                    else: print("🎒 Sem poções!")
                elif acao == 'fugir':
                    if d20_fuga() + nivel > inimigo_atual['velocidade']:
                        print("💨 Fugiu!")
                        Combate = False
                        break

                if inimigo_atual['vida'] <= 0:
                    print(f"\n💀 {inimigo_atual['nome']} MORREU!")
                    xp += inimigo_atual['xp_drop']
                    monstros_matados += 1 
                    print(f"+{inimigo_atual['xp_drop']} XP ganho.")
                    verificar_levelup()
                    Combate = False
                    break
            
            turnos_sobrevividos += 1

# ==============================================================================
# TELA DE GAME OVER E PONTUAÇÃO
# ==============================================================================
print("\n" + "="*40)
print("☠️  G A M E   O V E R  ☠️")
print("="*40)
print(f"Heroi: {Nome} | Classe: {classe.capitalize()}")
print(f"Nível Alcançado: {nivel}")
print("-" * 40)

# CÁLCULO DA PONTUAÇÃO FINAL
# Fórmula: (Nível * 1000) + (Monstros * 50) + (Turnos * 10) + XP
pontuacao_final = (nivel * 1000) + (monstros_matados * 50) + (turnos_sobrevividos * 10) + xp

print(f"🏆 Monstros Matados: {monstros_matados}")
print(f"⚔️  Turnos Sobrevividos: {turnos_sobrevividos}")
print(f"✨ XP Acumulado: {xp}")
print(f"\n🎯 SCORE FINAL: {pontuacao_final}")
print("="*40)

# SALVANDO E EXIBINDO RANKING
print("Salvando seu score no banco de dados...")
salvar_pontuacao(Nome, classe, nivel, pontuacao_final)
exibir_ranking()

# usado ia para deixar o jogo mais bonito e entendivel, a logica e o codigo inteiramente criado por mim.