# BIM e IA — feed do podcast

Este repositório publica o feed RSS do podcast **BIM e IA com Thiago e Letícia** com os campos de autor e proprietário (`itunes:author` e `itunes:owner`) exigidos para a importação do podcast no YouTube.

A cada 30 minutos, um workflow do GitHub Actions lê o feed original, injeta esses campos preservando todos os episódios e áudios, e publica o resultado no GitHub Pages em `feed.xml`.
