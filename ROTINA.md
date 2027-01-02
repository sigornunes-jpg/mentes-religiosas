# Mentes Religiosas: guia de produção

Formato do roteiro (`roteiros/AAAA-MM-DD-HH.json`):

    {"cenario":"noite","figura":"velas","semente":12,"cenas":[
      {"texto":"gancho curto"},
      {"rotulo":"SALMO 23 (22), 1","texto":"“versículo”"},
      {"rotulo":"REFLEXÃO","texto":"..."},
      {"rotulo":"ORAÇÃO","texto":"..."},
      {"texto":"Se você crê, escreva AMÉM."}]}

- cenario: aurora, noite, manha, violeta, esmeralda
- figura: cruz, igreja, velas, montanhas, barco (mar com ondas e barco animados; para histórias do lago e da pesca), manto (tecido com franja balançando; ocupa a tela a partir de y=985, use textos de até 3 linhas), arvore (pessoa sentada no galho, copa e folhas ao vento; ocupa a tela a partir de y=1000), caminho (estrada até a luz e pessoa sentada com o braço erguido acenando; ocupa a tela a partir de y=1240)
- semente: número inteiro, muda estrelas e tom da música
- Padrão: 3 cenas, 7 a 10 s no total. A primeira cena é o gancho e já aparece inteira no quadro zero.
- `*palavra*` deixa a palavra dourada. `luz` (0 a 1, padrão 0.5) define a claridade inicial.
- `impacto` (true, opcional): movimento forte no 1º segundo; a câmera se afasta da luz e o gancho assenta no lugar. Gancho com até 3 linhas.
- Cada texto com no máximo 110 caracteres. Tempo e tamanho são automáticos. Sem emoji no vídeo.
- Prévia: `python3 video.py ROTEIRO.json previa.png 0 3 5 8`
- Vídeo: `python3 video.py ROTEIRO.json videos/AAAA-MM-DD-HH.mp4`
- Dependências: ffmpeg, numpy, Pillow

Temas em rodízio: salmo, evangelho, oração, santo do dia, reflexão, Nossa Senhora, família, gratidão.

Antes de criar, leia `aprendizados.md` e `metricas.json`.
