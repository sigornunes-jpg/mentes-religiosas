# Mentes Religiosas: guia de produção

Formato do roteiro (`roteiros/AAAA-MM-DD-HH.json`):

    {"cenario":"noite","figura":"velas","semente":12,"cenas":[
      {"texto":"gancho curto"},
      {"rotulo":"SALMO 23 (22), 1","texto":"“versículo”"},
      {"rotulo":"REFLEXÃO","texto":"..."},
      {"rotulo":"ORAÇÃO","texto":"..."},
      {"texto":"Se você crê, escreva AMÉM."}]}

- cenario: aurora, noite, manha, violeta, esmeralda
- figura: cruz, igreja, velas, montanhas
- semente: número inteiro, muda estrelas e tom da música
- 4 ou 5 cenas, cada texto com no máximo 110 caracteres. Tempo e tamanho são automáticos. Sem emoji no vídeo.
- Prévia: `python3 video.py ROTEIRO.json previa.png 2 6 11 16`
- Vídeo: `python3 video.py ROTEIRO.json videos/AAAA-MM-DD-HH.mp4`
- Dependências: ffmpeg, numpy, Pillow

Temas em rodízio: salmo, evangelho, oração, santo do dia, reflexão, Nossa Senhora, família, gratidão.
