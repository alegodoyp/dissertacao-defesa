# Dissertação IPT — estrutura LaTeX reconstruída

Reconstrução do projeto LaTeX a partir de `dissertacao_pre_defesa.pdf`
(87 páginas, gerada em jun/2026 com "Template IPT").

## Como compilar

```bash
latexmk -lualatex dissertacao.tex     # recomendado
# ou
lualatex dissertacao && biber dissertacao && lualatex dissertacao && lualatex dissertacao
```

No Overleaf: menu *Compiler* → **LuaLaTeX**.

## Dependências

- Classe `abntex2`
- `biblatex` + `biblatex-abnt` + **biber** (não `bibtex`)
- `fontspec` (por isso LuaLaTeX/XeLaTeX), `newfloat`, `listings`, `pdfpages`,
  `booktabs`, `amsmath`, `backref`
- Fonte **Arial** instalada no sistema. Se não tiver, troque em
  `dissertacao.tex` por `\setmainfont{TeX Gyre Heros}` (metricamente
  equivalente à Helvetica).

## Estrutura

```
dissertacao.tex              arquivo principal (preâmbulo + ordem dos elementos)
referencias.bib              36 entradas BibLaTeX (35 citadas + 1 complementar)
elementos/
  dados.tex                  autor, título, banca, orientadores, preâmbulos
  capa.tex                   capa
  folha-aprovacao.tex        folha de aprovação (padrão IPT, com a banca)
  folha-rosto.tex            folha de rosto
  ficha-catalografica.tex    página de imagem (ver observação abaixo)
  resumo.tex / abstract.tex
  abreviaturas.tex           25 siglas
capitulos/
  01-introducao.tex
  02-revisao-sistematica.tex
  03-fundamentacao-teorica.tex
  04-pipeline-arquitetura.tex
  05-resultados-preliminares.tex
  06-plano-de-trabalho.tex
apendices/
  apendice-a.tex             \includepdf do artigo da RSL
  artigo_rsl.pdf             24 páginas extraídas do PDF original
  apendice-b.tex             Quadro 5 (critérios de inclusão)
figuras/                     11 figuras + ficha catalográfica (PNG, 350 dpi)
```

## Detalhes da reconstrução

- **Motor**: as fontes embutidas no PDF (ArialMT e LMMono em CID/Identity-H,
  matemática em Computer Modern) indicam LuaLaTeX/XeLaTeX + `fontspec`, não
  pdfLaTeX.
- **Bibliografia**: o formato das entradas (`[S. l.: s. n.]`, `arXiv: …`,
  `Disponível em:`) é o de `biblatex-abnt`, daí a escolha por biber.
- **Quadros**: a ABNT distingue *Quadro* de *Tabela*; o ambiente flutuante
  `quadro` é declarado via `newfloat` e alimenta a "Lista de Quadros".
- **Figuras**: extraídas por recorte da região da imagem em cada página a
  350 dpi (preserva a aparência e o canal alpha achatado sobre branco). São
  rasterizações — se você ainda tiver os originais vetoriais (PDF/SVG),
  substitua-os em `figuras/` para melhor qualidade.
- **Apêndice A**: no PDF original o artigo da SBC é um documento independente
  incluído via `pdfpages`. Foi extraído para `apendices/artigo_rsl.pdf`.
- **Ficha catalográfica**: no original é uma página inteiramente em imagem.
  Foi extraída para `figuras/ficha_catalografica.png`; se você tiver o PDF
  original da ficha, prefira `\includepdf`.

## Diferenças conhecidas em relação ao PDF

- Chaves de citação (`choi2024av2av`, `shi2022avhubert`, …) são novas — o
  original é irrecuperável a partir do PDF. Os nomes completos dos autores em
  `referencias.bib` foram completados a partir das publicações originais; a
  seção REFERÊNCIAS do PDF só traz "et al.".
- No PDF há uma referência quebrada ("consta do Apêndice ??") na seção 2.2.2.3;
  aqui ela aponta corretamente para o Apêndice B.
- Cheng et al. (2023) — MixSpeech e Di Gangi et al. (2019) aparecem nos
  Quadros 1, 2 e 5 mas **não** constam da lista REFERÊNCIAS do PDF; foram
  mantidos como texto simples, sem `\cite`. Vale adicioná-los ao `.bib`.
- Espaçamentos, quebras de página e a numeração final podem divergir levemente
  até que você recompile e ajuste os floats.
