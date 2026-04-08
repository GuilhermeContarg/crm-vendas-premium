# Relatório de Melhorias e Otimizações - Sistema Financeiro

Este relatório detalha as melhorias identificadas e as otimizações propostas para o ecossistema de ferramentas financeiras (Multi-Agentes e Gestão de Clientes).

## 1. Problemas Identificados (Bugs e Falhas de Design)

### Novos Agentes (Sistema Multi-Agente)
- **Parse de Números Frágil:** O método `_parse_number` em `agent_organizer.py` assume um formato fixo (PT-BR), o que pode falhar com números já formatados em padrão US ou sem separadores de milhar.
- **Detecção de CSV Limitada:** O parser de CSV (`_parse_csv`) usa um delimitador fixo (`;`), o que causa falhas se o arquivo usar vírgulas ou tabs.
- **Acúmulo de Arquivos Temporários:** Arquivos baixados do Google Drive em `temp_downloads` não são removidos após o processamento, consumindo espaço em disco desnecessariamente.
- **Feedback de Erro Genérico:** Em caso de falha na autenticação do Google Drive, o sistema pode travar ou fornecer logs pouco informativos ao usuário via interface web.
- **Dependências Incompletas:** O arquivo `requirements.txt` pode estar omitindo bibliotecas secundárias necessárias para o parse de formatos específicos (como `openpyxl` para Excel moderno).

### Sistema de Gestão (Legacy - SistemaGEstao.py)
- **Persistência Simples:** Uso de `json` para armazenamento de dados, o que não escala bem para grandes volumes de clientes e carece de atomicidade.
- **Interface Tkinter Datada:** A interface desktop é funcional, mas não segue padrões modernos de UX/UI e é difícil de manter.
- **Tratamento de Exceções:** Falta de `try-except` em operações críticas de IO e parsing de OFX.

## 2. Otimizações Propostas

### Performance e Arquitetura
- **Processamento Paralelo:** O `OrganizerAgent` pode ser otimizado para processar arquivos em paralelo usando `concurrent.futures`, especialmente útil para grandes volumes de Notas Fiscais.
- **Limpeza Automática:** Implementar um hook de `cleanup` no `run_system` para esvaziar a pasta `temp_downloads` após cada execução bem-sucedida.
- **Robustez no Parsing:** Implementar detecção automática de delimitadores em CSVs usando a biblioteca `csv.Sniffer`.

### Experiência do Usuário (UX)
- **Logs em Tempo Real:** Melhorar o sistema de logs via SSE no `app.py` para distinguir entre mensagens de status, aviso e erro (usando cores diferentes no terminal log).
- **Relatórios Consolidados:** Adicionar suporte para exportação em formato Excel (`.xlsx`) além do CSV, permitindo melhor formatação dos dados financeiros.

## 3. Segurança e Manutenção
- **Gestão de Segredos:** Reforçar que `.env`, `token.json` e `service_account.json` NUNCA devem ser commitados (adicionar ao `.gitignore`).
- **Logs de Auditoria:** Implementar um log persistente de operações realizadas (quem processou o quê e quando).

## 4. Próximos Passos (Correções Imediatas)
1. Corrigir `_parse_number` para suportar múltiplos formatos.
2. Implementar detecção de delimitador em `_parse_csv`.
3. Adicionar rotina de limpeza de arquivos temporários em `main.py`.
4. Atualizar `requirements.txt`.
