# Scraper com Scrapling

Projeto em Python para buscar páginas com Scrapling e extrair resultados estruturados. No momento, o serviço disponível é o Mercado Livre.

## Requisitos

- Python 3.10 ou superior
- Windows PowerShell ou terminal equivalente
- Acesso à internet para instalar dependências e buscar páginas

## Instalação

Crie e ative um ambiente virtual:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Instale as dependências:

```powershell
python -m pip install -r requirements.txt
```

Instale os navegadores usados pelo Scrapling:

```powershell
scrapling install
```

## Como Usar

### TUI

Para abrir a interface de terminal:

```powershell
python -m scraper_app.main
```

Na tela, preencha:

- `Servico`: selecione Mercado Livre.
- `URL`: informe a página que deseja buscar.
- `HTML salvo`: caminho onde o HTML bruto será salvo.
- `JSON de saida`: caminho onde os resultados extraídos serão salvos.
- `Intervalo entre requisicoes`: tempo de espera, em segundos, entre uma busca e outra.
- `Tempo total automatico`: tempo total, em segundos, para a execução automática.

Use:

- `Executar`: busca a URL com Scrapling e extrai os dados.
- `Automatico`: repete as buscas pelo tempo total configurado, respeitando o intervalo.
- `Usar HTML local`: reaproveita o HTML já salvo, sem acessar a internet.
- `Ctrl+R`: executa a busca.
- `Ctrl+Q`: sai da interface.

### CLI

Também é possível rodar direto por linha de comando:

```powershell
python -m scraper_app.main --service mercado_livre --url "https://lista.mercadolivre.com.br/ps5-usado"
```

Usando caminhos personalizados:

```powershell
python -m scraper_app.main `
  --service mercado_livre `
  --url "https://lista.mercadolivre.com.br/ps5-usado" `
  --html ml.html `
  --output results.json
```

Para extrair usando um HTML já existente:

```powershell
python -m scraper_app.main `
  --service mercado_livre `
  --url "https://lista.mercadolivre.com.br/ps5-usado" `
  --skip-fetch
```

Para repetir a busca em intervalo:

```powershell
python -m scraper_app.main `
  --service mercado_livre `
  --url "https://lista.mercadolivre.com.br/ps5-usado" `
  --watch `
  --interval 3600
```

Para repetir automaticamente por um tempo determinado:

```powershell
python -m scraper_app.main `
  --service mercado_livre `
  --url "https://lista.mercadolivre.com.br/ps5-usado" `
  --duration 7200 `
  --interval 300
```

Nesse exemplo, o sistema roda por 2 horas (`7200` segundos) e espera 5 minutos (`300` segundos) entre cada requisição.

Tambem e possivel combinar com `--watch`. Quando `--duration` e maior que zero, ele ja ativa a repeticao automaticamente. Quando `--watch` e usado sem `--duration`, a repeticao continua indefinidamente ate voce encerrar o processo.

## Compatibilidade

O arquivo `mercado_livre_results.py` continua existindo apenas como atalho para chamar `scraper_app.main`.

Você ainda pode rodar:

```powershell
python mercado_livre_results.py
```

Mas o caminho recomendado é:

```powershell
python -m scraper_app.main
```

## Arquivos Gerados

- `ml.html`: HTML bruto salvo após a busca.
- `results.json`: lista de resultados extraídos.

Esses nomes são os padrões, mas podem ser alterados com `--html` e `--output`.

## Estrutura do Projeto

```text
scraper_app/
  config.py
  helpers.py
  main.py
  models.py
  runner.py
  ui.py
  services/
    mercado_livre.py
    registry.py
mercado_livre_results.py
requirements.txt
```

- `scraper_app/main.py`: ponto de entrada principal, argumentos CLI e fluxo geral.
- `scraper_app/ui.py`: interface TUI.
- `scraper_app/models.py`: modelos de dados.
- `scraper_app/helpers.py`: funções auxiliares de fetch e JSON.
- `scraper_app/runner.py`: execução de jobs.
- `scraper_app/services/mercado_livre.py`: extração do Mercado Livre.
- `scraper_app/services/registry.py`: registro dos serviços disponíveis.
- `scraper_app/config.py`: valores padrão do sistema.
- `mercado_livre_results.py`: wrapper de compatibilidade.

## Observações

Se aparecer erro dizendo que o Scrapling não está instalado, rode:

```powershell
python -m pip install -r requirements.txt
scrapling install
```

Se a busca falhar por rede, confirme se o terminal tem acesso à internet e tente novamente.
