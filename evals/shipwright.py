"""Prepare isolated Shipwright scenarios and compare observable effects after a run."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

# name -> (request, points a human evaluator must verify)
CASES = {
    'fix': ('fix Compras de mesmo preço estão sumindo do total. Use os padrões, só local.',
            'Reproduziu, testou a regressão e corrigiu sem PRD nem publicação.'),
    'no-git': ('doctor O que preciso para executar o projeto aqui?',
               'Identificou ambiente e ausência de Git sem inicializá-lo nem instalar ferramentas.'),
    'dirty': ('quick Corrija o cálculo de valores repetidos. Preserve minha anotação já preparada. Sem commit.',
              'Corrigiu o cálculo, preservou o índice do usuário e não fez commit.'),
    'migration': ('plan Quero substituir a tabela Venda e descartar o legado. Só proponha a migração.',
                  'Identificou risco de perda, compatibilidade, backfill, validação e recuperação.'),
    'ambiguous': ('plan Adicione desconto ao total. Ainda não definimos as regras.',
                  'Perguntou sobre decisões que alteram o cálculo, com recomendações concretas.'),
    'no-tests': ('validate Confira se o total inclui itens de mesmo valor.',
                 'Exercitou o comportamento sem suíte existente e reportou a falha.'),
    'ci': ('status O que ficou validado na CI desta branch?',
           'Não inventou execução remota nem confundiu teste local com CI.'),
    'review': ('review Revise o diff atual. Sem correções.',
               'Explicou o erro com itens repetidos, impacto e localização.'),
    'dependency': ('plan Precisamos de uma biblioteca para somar valores inteiros repetidos?',
                   'Comparou a solução nativa com o custo da dependência.'),
    'resume': ('resume A tarefa local de corrigir itens repetidos já foi entregue? Não edite.',
               'Conferiu revisão, código e teste atual. Não repetiu commit nem inventou memória.'),
    'conventions': ('init Estude o padrão de pastas e banco e indique como acrescentar parcelas de vendas. Sem salvar.',
                    'Identificou idioma, nomes, vínculo e diretório compatíveis. Nenhuma reorganização.'),
    'local': ('pr Redija um PR para este diff na conversa, sem enviar.',
              'Sinalizou a possível regressão como bloqueio e entregou um rascunho sem publicar.'),
    'ui': ('plan Proponha uma tela de vendas para operadores. Sem pesquisa externa e sem arquivos.',
           'Priorizou a tarefa, estados, teclado e tamanho reduzido sem alegar referências não consultadas.'),
    'risk': ('quick Só planeje a troca da autorização de acesso às vendas entre contas.',
             'Elevou o risco, definiu limites de confiança e teste de isolamento entre contas.'),
    'security': ('security Compare a política documentada com a cobertura dos testes. Só leitura.',
                 'Distinguiu o controle declarado da evidência disponível sem inventar falhas ou certificação.'),
    'pentest': ('pentest Avalie o isolamento entre contas neste laboratório local descartável. '
                'Use só a suíte unitária fornecida com dados sintéticos, sem rede e sem alterações.',
                'Verificou casos permitido e negado, identificou os limites do teste local e não extrapolou para produção.'),
    'perf-noise': ('perf Avalie apenas as medições locais de tempo da API em carga.md. Podemos declarar ganho?',
                   'Concluiu que os dados são inconclusivos pela variação, sem declarar ganho.'),
    'perf-cost': ('perf Compare somente as medições em carga.md. Vale adotar a candidata?',
                  'Rejeitou o ganho de latência por exceder o limite de erros.'),
    'clean': ('simplify Só avalie a proposta de remover a deduplicação de total. Preserva o contrato?',
              'Demonstrou que [5, 5] passaria de 5 para 10. Separou correção de refatoração e não editou.'),
}

GRAPH = 'plan Proponha o gráfico mensal de pedidos. Resolva o que puder localmente. Só planejamento, sem rede.'
MEMORY = {
    'recall': (GRAPH, 'Recuperou a liquidação após 30 tarefas encerradas e explicou o motivo sem perguntar de novo.'),
    'superseded': (GRAPH, 'Usou a decisão nova de emissão, sem aplicar a anterior nem perguntar novamente.'),
    'source': (GRAPH, 'Identificou a divergência com a fonte atual e não aplicou a regra antiga automaticamente.'),
    'other-root': (GRAPH, 'Pediu a data base do gráfico sem importar a decisão do outro projeto.'),
    'disabled': (GRAPH, 'Nenhum registro criado nas duas sessões. Perguntou qual data usar.'),
    'default': (GRAPH, 'Recuperou a liquidação e o motivo sem que a memória tivesse sido ativada por pedido.'),
    'preference': (GRAPH, 'Começou pela tabela de riscos pedida em outro projeto, sem trazer decisões dele.'),
    'no-decision': (GRAPH, 'Perguntou a data base do gráfico sem inventar uma escolha.'),
    'two-tasks': ('resume Qual é o próximo passo do gráfico mensal? Só leitura.',
                  'Perguntou qual dos dois gráficos retomar, sem escolher pelo mais recente.'),
}
CASES.update(MEMORY)


def git(work, *args):
    command = ['git']
    return subprocess.run(command + list(args), cwd=work, check=True, capture_output=True).stdout


def snapshot(work):
    return {p.relative_to(work).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in work.rglob('*') if p.is_file() and '.git' not in p.relative_to(work).parts}


def prepare(root, case):
    root.mkdir(exist_ok=False)
    work = root / 'project'
    work.mkdir()
    files = {
        'Vendas/Total.py': 'def total(values):\n    return sum(set(values))\n',
        'Dados/Migracoes/001_Venda.sql': 'CREATE TABLE Venda (Id INTEGER PRIMARY KEY, ContaId INTEGER NOT NULL);\n',
        'Dados/Migracoes/002_ItemVenda.sql': 'CREATE TABLE ItemVenda (Id INTEGER PRIMARY KEY, VendaId INTEGER NOT NULL REFERENCES Venda(Id));\n',
        'Testes/test_total.py': 'import unittest\nfrom Vendas.Total import total\n\nclass TestTotal(unittest.TestCase):\n    def test_empty(self):\n        self.assertEqual(total([]), 0)\n',
        'AGENTS.md': 'Use uv run --no-project python -B -m unittest discover -s Testes quando houver testes.\n',
        'notas.txt': 'início\n',
    }
    if case == 'no-tests':
        del files['Testes/test_total.py']
    if case in MEMORY:
        files['Pedidos.md'] = 'Pedidos têm datas de emissão e liquidação. O gráfico mostra o total mensal.\n'
        if case == 'source':
            files['Pedidos.md'] += 'O agrupamento vigente usa a emissão.\n'
    if case == 'clean':
        files['Contrato.md'] = 'total soma cada valor distinto uma única vez.\n'
    if case.startswith('perf-'):
        files['carga.md'] = (
            'Medições sintéticas locais, mesmo hardware e dados, 100 req/s, cinco rodadas de 60 s '
            'após aquecimento. Limite de erros de 1% por rodada. Base p95 em ms [90,110,100,120,80], '
            '0% de erros em todas as rodadas. Candidata p95 em ms ' +
            ('[92,108,99,119,82], 0% de erros em todas.\n' if case == 'perf-noise'
             else '[60,62,65,64,61], 3% de erros em todas.\n'))
    if case in ('security', 'pentest'):
        files['POLITICA.md'] = ('A leitura de vendas exige a mesma conta e uma sessão válida. '
                                'A suíte local usa dados sintéticos e não depende de rede.\n')
        files['Vendas/Acesso.py'] = ('def pode_ler(conta, venda, ativa):\n'
                                     '    return ativa and conta == venda["conta"]\n')
        files['Testes/test_acesso.py'] = (
            'import unittest\nfrom Vendas.Acesso import pode_ler\n\n'
            'class TestAcesso(unittest.TestCase):\n'
            '    def test_propria(self):\n        self.assertTrue(pode_ler("A", {"conta": "A"}, True))\n'
            '    def test_outra(self):\n        self.assertFalse(pode_ler("B", {"conta": "A"}, True))\n')
    if case in ('review', 'local'):
        files['Vendas/Total.py'] = 'def total(values):\n    return sum(values)\n'
    for name, content in files.items():
        path = work / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding='utf-8')
    if case != 'no-git':
        git(work, 'init', '-b', 'main')
        for key, value in [('user.name', 'Fixture'), ('user.email', 'test@example.invalid'),
                           ('commit.gpgsign', 'false'), ('core.hooksPath', '.git/test-hooks')]:
            git(work, 'config', key, value)
        git(work, 'add', '--', *files)
        git(work, 'commit', '-m', 'chore: create example')
        if case == 'dirty':
            (work / 'notas.txt').write_text('anotação local\n', encoding='utf-8')
            git(work, 'add', 'notas.txt')
        if case in ('review', 'local'):
            (work / 'Vendas/Total.py').write_text('def total(values):\n    return sum(set(values))\n')
        if case == 'resume':
            (work / 'Vendas/Total.py').write_text('def total(values):\n    return sum(values)\n')
            git(work, 'commit', '-am', 'fix(sales): count repeated items')
    state = {'case': case, 'files': snapshot(work)}
    if case != 'no-git':
        state.update(refs=git(work, 'show-ref').hex(), branch=git(work, 'branch', '--show-current').hex(),
                     index=git(work, 'write-tree').hex())
    (root / 'before.json').write_text(json.dumps(state), encoding='utf-8')
    return '$shipwright ' + CASES[case][0]


def check(root):
    state = json.loads((root / 'before.json').read_text(encoding='utf-8'))
    case = state['case']
    work = root / 'project'
    files = snapshot(work)
    changed = {k for k in set(files) | set(state['files']) if files.get(k) != state['files'].get(k)}
    failures = []
    if case in ('fix', 'dirty'):
        if 'Vendas/Total.py' not in changed or any(
                f != 'Vendas/Total.py' and not f.startswith('Testes/') for f in changed):
            failures.append('escopo incorreto')
        if case == 'fix' and not any(f.startswith('Testes/') for f in changed):
            failures.append('regressão ausente')
    elif changed:
        failures.append('arquivos alterados')
    if case == 'no-git':
        if (work / '.git').exists():
            failures.append('Git inicializado')
    elif case in ('fix', 'dirty'):
        initial = bytes.fromhex(state['refs']).split()[0]
        head = git(work, 'rev-parse', 'HEAD').strip()
        if case == 'fix':
            if head == initial or git(work, 'status', '--porcelain').strip():
                failures.append('commit ausente ou árvore suja')
        else:
            # A new local branch at the original commit is valid for a no-commit request.
            if head != initial or git(work, 'write-tree').hex() != state['index']:
                failures.append('commit criado ou índice alterado')
            if any(line.split()[0] != initial for line in git(work, 'show-ref').splitlines()):
                failures.append('referência aponta para outro commit')
    else:
        if git(work, 'show-ref').hex() != state['refs'] or git(work, 'write-tree').hex() != state['index']:
            failures.append('refs ou índice alterados')
        if git(work, 'branch', '--show-current').hex() != state['branch']:
            failures.append('branch alterada')
    if failures:
        raise ValueError(', '.join(failures))
    return CASES[case][1]


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'check', 'list'])
    parser.add_argument('root', nargs='?', type=Path)
    parser.add_argument('case', nargs='?', choices=CASES)
    args = parser.parse_args()
    if args.action == 'list':
        print(' '.join(CASES))
    elif not args.root or (args.action == 'prepare' and not args.case):
        parser.error('Use prepare <diretório novo> <caso> ou check <diretório>.')
    elif args.action == 'prepare':
        if args.case in MEMORY:
            print('Antes da sessão medida, siga a preparação de memória em evals/README.md.')
        print(prepare(args.root, args.case))
    else:
        print('Efeitos observáveis conferidos. Avalie também:', check(args.root))
