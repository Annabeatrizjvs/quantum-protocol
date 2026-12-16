# Quantum Protocol em português

[Início](../README.md) · [Galeria das nove telas](gallery.md) · [Método e referências](methods.md)

## Abrir no Windows

Extraia o ZIP. Abra no VS Code a pasta que contém o README e a pasta **qprotocol**. Os módulos precisam ficar juntos. Abra **Terminal → New Terminal**. Se estiver vendo `>>>`, use `exit()` para voltar ao PowerShell.

Crie um ambiente isolado dentro desta pasta e execute uma linha de cada vez.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe quantum_protocol.py 9 --seed 42
```

Se já tiver um ambiente funcional com NumPy e Matplotlib, aponte para o executável dele. Não é preciso ativar scripts. Ao executar pelo terminal, feche o gráfico para liberar a linha de comando. O número final da tela pode ser trocado de 1 a 9 e a opção de semente é facultativa.

## Roteiro de investigação

1. **Um qubit.** Compare 0° e 180° antes e depois da segunda Hadamard. O gráfico separa a teoria de 256 medições simuladas. Cada medição usa uma preparação independente.
2. **Esfera de Bloch.** Prepare |+⟩. Clique em Z +90° e depois X +90°. A seta deve sair de +X, passar por +Y e chegar a +Z. A chance de medir 1 passa por 50%, 50% e 0%. Arrastar a câmera preserva o estado.
3. **Emaranhamento.** Em 90°, compare a pureza local com a CNOT ligada e desligada. A concorrência calculada vale para um par puro e vai de zero a um.
4. **Estados de Bell.** Em Z, Φ+ e Φ− produzem os mesmos pares. Troque para X e identifique qual estado passa a produzir resultados opostos.
5. **Teletransporte.** Fixe θ e φ e selecione cada ramo de Alice. A probabilidade de cada ramo é 25%. Depois das correções, confira a fidelidade de Bob. Os dois bits precisam ser comunicados. O modelo não transmite matéria.
6. **Fourier quântica.** Compare 3 e 3,5 ciclos. Clique em medir várias vezes para separar a distribuição calculada de uma única amostra. O circuito usa três qubits. O simulador consegue inspecionar amplitudes que uma única medição física não devolveria.
7. **Decoerência.** Em θ = 90°, compare 0, 1 e 5 unidades de T₂. A probabilidade em Z permanece em 50%, embora a pureza caia. Em θ = 0°, observe o estado protegido contra esse modelo específico de perda de fase.
8. **Correção.** Com entrada |0⟩, compare X₃ e X₁X₂. Ambos geram a síndrome 01. Agora selecione |+⟩ e aplique Z₁. O código protege uma inversão X e não detecta o erro de fase Z. A entrada |ψ⟩ usa θ = 65° e φ = 40°.
9. **Bell–CHSH.** Use β = 45° e visibilidade 1. Compare Φ+ e Mistura. Em Φ+, diminua a visibilidade de 0,71 para 0,70. Observe o limite 2 na curva. Depois compare 64 e 4.096 pares por configuração em v = 0,80. Cada alteração sorteia uma nova amostra. Não escolha só o resultado mais favorável.

## Para estudar o código

Execute na raiz. O estudo leva os resultados para `runs/chsh`. Os gráficos salvos pela interface vão para `resultados`. Para comparar versões, escolha uma nova pasta com `--out`.

```powershell
.\.venv\Scripts\python.exe -m qprotocol.acoustics
.\.venv\Scripts\python.exe -m qprotocol.study --repeats 2000 --seed 20261216
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m qprotocol.gallery
```

Comece por `qprotocol/core.py`. O operador `@` representa produto matricial. Em `qprotocol/chsh.py`, acompanhe o caminho da matriz densidade aos projetores, probabilidades, contagens e correlações. O teste `test_exports` recompõe o resultado a partir das contagens gravadas.

## Miniestudo para o seu portfólio

Registre uma previsão para outra visibilidade. Copie o arquivo de resultados para comparar. Altere a semente e repita mantendo o mesmo número de pares. Explique por que o valor esperado se mantém e por que a contagem muda. Documente também um caso que contradisse sua previsão.
