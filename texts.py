# Todas as mensagens voltadas ao usuário ficam aqui, no tema do Banguela (o gato).
# Use {campos} nomeados e formate com .format(...) em quem chama.

# /start — primeira vez que a pessoa fala com o bot
WELCOME_NEW = (
    "🐱 Miau! Eu sou o Banguela, o gato meteorologista.\n\n"
    "Eu fico de olho no céu e te aviso quando vai chover amanhã, pra você não "
    "sair de casa e voltar todo molhado feito eu quando esqueço a janela aberta.\n\n"
    "Pra começar, me diz onde você mora com:\n"
    "/setlocation <cidade>\n\n"
    "Exemplo: /setlocation Porto Alegre"
)

# /start — quem já configurou a cidade
WELCOME_BACK_WITH_LOCATION = (
    "🐱 Que bom te ver de novo, {first_name}!\n\n"
    "Já estou de plantão pra {city}. Todo dia às 18h eu te dou uma patada "
    "gentil se a previsão apontar chuva pro dia seguinte. 🐾\n\n"
    "Quer mudar de cidade? É só usar /setlocation <cidade>."
)

# /start — voltou mas ainda não configurou cidade
WELCOME_BACK_NO_LOCATION = (
    "🐱 Oi de novo, {first_name}!\n\n"
    "Ainda não sei onde você mora, então não consigo farejar a chuva pra você.\n"
    "Me conta com: /setlocation <cidade>"
)

# /setlocation sem cidade — pergunta a cidade e espera a próxima mensagem
SETLOCATION_PROMPT = (
    "🐱 Miau! E qual é a cidade?\n"
    "Pode mandar só o nome dela na próxima mensagem que eu já vou farejar o céu de lá. 🐾\n\n"
    "Exemplo: Porto Alegre"
)

# /setlocation — cidade não encontrada
LOCATION_NOT_FOUND = (
    "🙀 Farejei por tudo mas não achei \"{city}\".\n"
    "Confere se escreveu certinho e tenta de novo."
)

# /setlocation — sucesso
LOCATION_SET = (
    "😻 Prontinho! Agora vigio o céu de {city} pra você.\n\n"
    "Todo dia às {alert_time}, se a previsão apontar chuva pro dia seguinte, "
    "eu te aviso com um miado. 🐾\n\n"
    "Quer outro horário? É só usar /setalerttime HH:MM."
)

# Alerta diário de chuva — cabeçalho e linha por horário
RAIN_ALERT_HEADER = "🌧️ Miau de alerta! Amanhã tem chance de chuva em {city}:\n"
RAIN_ALERT_LINE = "  {hour} → {prob}% de chance"

# /hoje e /amanha — consulta de previsão sob demanda

# pediu previsão mas ainda não tem cidade definida
FORECAST_NO_LOCATION = (
    "🙀 Quero farejar o céu pra você, mas ainda não sei onde você mora.\n"
    "Define sua cidade com /setlocation <cidade>."
)

# cabeçalhos quando TEM chance de chuva (reaproveita RAIN_ALERT_LINE nas linhas)
FORECAST_TODAY_RAIN_HEADER = "🌧️ Farejei o céu de hoje em {city} e tem chance de chuva:\n"
FORECAST_TOMORROW_RAIN_HEADER = "🌧️ Espiando o amanhã em {city}, a previsão aponta chuva:\n"

# respostas quando NÃO tem chance de chuva
FORECAST_TODAY_NO_RAIN = (
    "😸 Farejei o céu de hoje em {city} e não senti cheiro de chuva. "
    "Pode soltar o pelo! 🐾"
)
FORECAST_TOMORROW_NO_RAIN = (
    "😻 Espiei o amanhã em {city} e o céu parece limpo. "
    "Nada de chuva no meu radar de bigodes. 🐾"
)

# ressalva anexada às consultas sob demanda (/hoje e /amanha): o tempo muda ao
# longo do dia, então duas espiadas seguidas podem dar resultados diferentes.
# Uma variante é sorteada a cada consulta (mesmo padrão de ECHO_REPLIES).
FORECAST_CAVEATS = [
    "\n\nO céu muda de ideia, viu? A previsão pode mudar depois. 🐾",
    "\n\nEspia de novo mais tarde, que a previsão pode estar diferente. 🐾",
    "\n\nIsso é o que farejo agora, mas o vento muda e a previsão pode mudar junto. 🐾",
    "\n\nO céu não me assinou contrato, então a previsão ainda pode mudar. 🐾",
    "\n\nFarejei assim por enquanto, mas a previsão ainda pode virar até lá. 🐾",
]

# Respostas aleatórias quando a pessoa manda um texto qualquer (não é comando).
# Uma delas é sorteada a cada mensagem.
ECHO_REPLIES = [
    "🐱 Miau. (tradução: não entendi, mas tá tudo bem)",
    "😼 Prrr... eu só falo a língua da chuva. Tenta /status pra ver seus alertas.",
    "🐾 Miaaau? Cutucou o gato errado, eu só sei prever chuva. Use /setlocation pra começar.",
    "🙀 Miau?! Achei que era hora da ração. Não era?",
    "😺 Ronronando... manda um /status que eu te mostro o que ando vigiando.",
    "🐱 Miau miau. Isso aí eu não sei, mas chuva de amanhã eu sei.",
    "😸 Dei uma espreguiçada e não entendi. Tenta um comando do menu '/'.",
]

# /pause — alertas pausados com sucesso
ALERTS_PAUSED = (
    "😴 Miau... vou tirar uma soneca e parar de te avisar sobre chuva.\n"
    "Quando quiser me acordar, é só usar /resume."
)

# /pause — não tinha nada agendado pra pausar
ALERTS_ALREADY_PAUSED = (
    "😹 Eu já estava dormindo! Seus alertas continuam pausados.\n"
    "Use /resume quando quiser me acordar."
)

# /resume — alertas retomados com sucesso
ALERTS_RESUMED = (
    "😺 Acordei e estiquei as patas! Volto a te avisar sobre chuva em {city}, "
    "todo dia às {alert_time}. 🐾"
)

# /resume — pediu pra retomar mas não tem cidade definida
ALERTS_RESUME_NO_LOCATION = (
    "🙀 Quero te avisar, mas ainda não sei onde você mora.\n"
    "Define sua cidade com /setlocation <cidade>."
)

# /resume — não estava pausado
ALERTS_NOT_PAUSED = (
    "😸 Eu já estou de plantão pra {city}! Não precisa me acordar."
)

# /status — mostra a configuração atual
STATUS_NO_LOCATION = (
    "🐱 Ainda não sei onde você mora, então não tem alerta configurado.\n"
    "Define sua cidade com /setlocation <cidade>."
)

STATUS_ACTIVE = (
    "🐾 Status do Banguela:\n\n"
    "📍 Cidade: {city}\n"
    "⏰ Alerta diário: {alert_time}\n"
    "✅ Alertas: ativos\n\n"
    "Quer mudar o horário? Use /setalerttime HH:MM.\n"
    "Quer descansar meus bigodes? Use /pause."
)

STATUS_PAUSED = (
    "🐾 Status do Banguela:\n\n"
    "📍 Cidade: {city}\n"
    "⏰ Alerta diário: {alert_time}\n"
    "😴 Alertas: pausados\n\n"
    "Me acorde quando quiser com /resume."
)

# /setalerttime — sem argumento ou formato errado
SETALERTTIME_USAGE = (
    "🐱 Me diz o horário assim: /setalerttime HH:MM\n"
    "Exemplo: /setalerttime 09:00 (formato de 24h, do 00:00 às 23:59)."
)

# /setalerttime sem horário — pergunta e espera a próxima mensagem
SETALERTTIME_PROMPT = (
    "🐱 Miau! E a que horas você quer que eu te avise?\n"
    "Manda só o horário no formato HH:MM na próxima mensagem. 🐾\n\n"
    "Exemplo: 09:00 (formato de 24h, do 00:00 às 23:59)."
)

# /setalerttime — ainda não tem cidade definida
SETALERTTIME_NO_LOCATION = (
    "🙀 Primeiro me conta onde você mora, senão não sei em que fuso te acordar.\n"
    "Define com /setlocation <cidade> e depois escolhe o horário."
)

# /setalerttime — sucesso
SETALERTTIME_SET = (
    "😻 Prontinho! A partir de agora eu faro o céu de {city} e te aviso "
    "todo dia às {alert_time}. 🐾"
)


# Descrições dos comandos que aparecem no menu "/" do Telegram
COMMAND_DESCRIPTIONS = {
    "start": "🐱 Começar a conversar com o Banguela",
    "setlocation": "📍 Definir sua cidade pros alertas de chuva",
    "setalerttime": "⏰ Definir o horário do alerta diário (HH:MM)",
    "hoje": "☀️ Ver a previsão de chuva de hoje",
    "amanha": "🌧️ Ver a previsão de chuva de amanhã",
    "status": "🐾 Ver seus alertas configurados",
    "pause": "😴 Pausar os alertas de chuva",
    "resume": "😺 Retomar os alertas de chuva",
}
