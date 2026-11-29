# Clipe para testar miniaturas

`thumbnail-blue.mp4` é um vídeo sintético azul de 64×48 px, um segundo, gerado localmente. Não contém captura de jogo, áudio ou dados de usuário. Comando de geração:

```
ffmpeg -v error -f lavfi -i color=c=blue:s=64x48:d=1 -c:v mpeg4 thumbnail-blue.mp4
```

O arquivo permite testar o decoder Qt também no Windows sem depender de ffmpeg instalado como programa. O teste copia a fixture para um diretório isolado e verifica a miniatura e a preservação dos bytes do original.

`ggdeals-persona-offer.html` preserva somente o formato dos campos públicos observados em Persona 5 Royal BR em 29/11/2026. O link de saída foi substituído por fixture. `label-base-price` contém o valor de referência; o tooltip da fonte identifica a referência Steam. O caso não representa chamada autenticada à API e não usa o menor histórico como preço original.
