# IsiX plugin catalog

[Português](#catálogo-de-plugins-do-isix)

The GitHub edition of IsiX reads [index.json](index.json). Each identifier has one current release. The initial catalog is empty. The App Store edition does not use this catalog.

## Submit or update a plugin

1. Publish the source at a fixed revision with a declared license. Include the source URL and commit, author, license identifier, minimum IsiX version and a short English summary. Additional translations are welcome. For source hosted here use `plugins/Name/` and include an `ORIGIN.md` with the upstream URL, revision, license, credits and local changes for third-party code.
2. Sign the bundle with Developer ID, notarize it, staple the ticket, then put a single plugin bundle at the root of a ZIP. Use the native format or either supported legacy extension. Upload the ZIP to a tagged GitHub release in the source repository. Avoid moving tags and latest-release URLs.
3. If you cannot sign the build, ask the maintainer to build a specific upstream tag and host the release here. Redistribution requires a permissive or LGPLv3-compatible license, preservation of notices and notification of the author.
4. On macOS with Python 3.9+ and Xcode, run the command below and enter the requested metadata. Add its JSON object to the plugins array or replace the previous entry for that identifier. Run the full index check and open a pull request. Include the tag and the verification result. Check every download again before merging.

```sh
python3 tools/verify-index.py --entry Example.isixplugin.zip
python3 tools/verify-index.py
```

The verifier checks HTTPS, byte count, SHA-256, bundle identity and version, architectures, signature and notarization. A replaced ZIP requires a new review. The repository uses [LGPL version 3](LICENSE) with the accompanying [GPL version 3 terms](COPYING). Each plugin retains its own license.

# Catálogo de plugins do IsiX

A edição do IsiX distribuída pelo GitHub lê [index.json](index.json). Há uma versão atual por identificador. O catálogo inicial está vazio. A edição da App Store não consulta este catálogo.

## Propor ou atualizar um plugin

1. Publique o código com revisão fixa e licença declarada. Informe o endereço do código, o commit, o autor, a licença, a versão mínima do IsiX e um resumo em inglês. Pode incluir traduções. Para hospedar código aqui, use `plugins/Nome/`. Em cópias de terceiros, registre em `ORIGIN.md` a origem, revisão, licença, créditos e alterações locais.
2. Assine o pacote com Developer ID, faça a notarização e anexe o comprovante com stapler. Coloque um único pacote de plugin na raiz do ZIP, no formato nativo ou em um dos dois formatos antigos aceitos. Envie o ZIP para uma release com tag fixa no repositório do código. Evite tags móveis e URLs da última versão.
3. Se precisar de assinatura, peça ao mantenedor que compile uma tag específica e hospede a release aqui. A redistribuição exige licença permissiva ou compatível com a LGPLv3, preservação dos avisos e comunicação ao autor.
4. No macOS com Python 3.9+ e Xcode, execute os comandos acima. O primeiro pede os metadados e gera a entrada. Inclua o objeto na lista de plugins ou substitua a versão anterior do mesmo identificador. O segundo verifica todo o índice. Abra um pull request com a tag e o resultado. Confira novamente todos os downloads antes de integrar.

O verificador confere HTTPS, tamanho, SHA-256, identidade e versão do pacote, arquiteturas, assinatura e notarização. Trocar um ZIP exige nova revisão. O repositório usa a [LGPL versão 3](LICENSE) com os termos da [GPL versão 3](COPYING). Cada plugin conserva sua própria licença.
