"""Desktop controls and plots. Labels are in Brazilian Portuguese."""
from pathlib import Path
from datetime import datetime
import textwrap

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button
from matplotlib.lines import Line2D

from .core import (
    ZERO, X, H, BELL, one_qubit, probabilities, ket, density, bloch,
    angles, rotate, pair, entanglement, bell_probs, teleport, fidelity,
    phase_ramp, qft, dephase, purity, repetition,
)
from .chsh import analytic, simulate, radius

# ── Interface do laboratório ─────────────────────────────────────────────
BG, SIDE, PANEL, LINE = "#080e1c", "#0e192c", "#12223b", "#2a405b"
INK, MUTED, AQUA, PINK, LILAC, GOLD = "#f2f6ff", "#a8bfd6", "#55eadc", "#ff90c4", "#b6acff", "#ffce78"
NAMES = ["Um qubit", "Esfera de Bloch", "Emaranhamento", "Estados de Bell",
         "Teletransporte", "Fourier quântica", "Decoerência", "Correção de erros", "Bell–CHSH"]
INTROS = [
    "Compare a previsão da regra de Born com 256 preparações e medições na base Z.",
    "Arraste a esfera para mover a câmera. Os controles abaixo alteram o estado.",
    "Prepare A com uma rotação Y de ângulo θ. Use A como controle e B como alvo.",
    "Meça os dois qubits na mesma base e compare a frequência dos pares de resultados.",
    "Alice mede dois qubits e comunica dois bits. Bob usa esses bits para recuperar o estado.",
    "A QFT de 3 qubits transforma as fases de 8 amplitudes em uma distribuição de saída.",
    "Acompanhe a perda de coerência de fase sem troca de energia com o ambiente.",
    "Codifique α|0⟩ + β|1⟩ como α|000⟩ + β|111⟩ e teste o limite da correção de uma inversão.",
    "Teste quatro pares de observáveis. Cada ajuste gera uma nova amostra simulada.",
]
QUIZ = [

    ("Sem a segunda H, dá para distinguir 0° de 180° medindo em Z?",
     "Não. As duas fases dão 50% para cada saída em Z. A segunda H faz as amplitudes interferirem e revela a diferença."),
    ("Prepare |+⟩ e gire 90° em Z. A chance de medir 1 muda?",
     "Não. A ponta gira no equador, mas z continua em zero. Na base Z, P(1) = (1 − z)/2. Experimente medir em Y no código."),
    ("Em θ = 90°, o que muda quando você desliga a CNOT?",
     "Com a CNOT, o par é Φ+ e A está maximamente misto. Sem ela temos |+⟩⊗|0⟩, um produto de estados puros."),
    ("Como distinguir Φ+ de Φ− se ambos só produzem 00 ou 11 em Z?",
     "Meça os dois em X. Φ+ dá resultados iguais e Φ− dá resultados opostos. O sinal da fase relativa importa."),
    ("Bob consegue recuperar qualquer estado sem receber os dois bits?",
     "Não. Sem os bits, a média dos quatro ramos de Bob é I/2. Após a medição, Alice não conserva a mensagem original."),
    ("Por que a saída se espalha ao passar de 3 para 3,5 ciclos?",
     "Os índices da QFT são inteiros. Com 3,5 ciclos, as amplitudes se concentram perto de 3 e 4, mas há peso em outros índices."),
    ("A perda de coerência sempre reduz a pureza do qubit?",
     "Não. Comece em θ = 0°. O estado |0⟩ já tem termos fora da diagonal nulos. O desfasamento puro o preserva."),
    ("Por que X₁X₂ engana o decodificador? Teste com |0⟩.",
     "X₁X₂ e X₃ têm a mesma síndrome 01. Ao aplicar X₃, o decodificador completa uma inversão lógica em vez de recuperar |0⟩."),
    ("A mistura clássica imita Φ+ em Z. E no teste com β = 45°?",
     "Em v = 1, a mistura dá S = √2 e Φ+ dá 2√2. Verifique o S teórico. Uma amostra pequena pode ultrapassar 2 por acaso."),
]


def pct(x):
    return f"{x:.1%}".replace(".", ",")


def dec(x, n=2):
    return f"{0 if abs(x)<1e-12 else x:.{n}f}".replace(".", ",")


class Lab:
    def __init__(self, first=2, seed=None):
        self.rng = np.random.default_rng(seed)
        plt.rcParams.update({
            "figure.facecolor": BG, "axes.facecolor": PANEL, "axes.edgecolor": LINE,
            "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED,
            "font.family": "DejaVu Sans", "font.size": 10, "text.color": INK,
            "savefig.facecolor": BG, "toolbar": "None",
        })
        self.fig = plt.figure(figsize=(11.45, 6.5), dpi=98)
        self.fig.canvas.manager.set_window_title("Quantum Protocol")
        self.widgets = []
        self.load(first)

    def text(self, x, y, s, size=10, color=INK, bold=False, **kw):
        return self.fig.text(x, y, s, fontsize=size, color=color, va="center",
                             weight="bold" if bold else "normal", **kw)

    def button(self, rect, label, callback, selected=False, left=False):
        b = Button(self.fig.add_axes(rect), label, color="#14414d" if selected else PANEL,
                   hovercolor="#22506a")
        b.label.set(fontsize=10, color=AQUA if selected else INK,
                    weight="bold" if selected else "normal")
        if left:
            b.label.set(ha="left", x=.056)
        b.on_clicked(lambda e: callback())
        self.widgets.append(b)
        return b

    def row(self, x, y, width, items, active=None):
        step = width/len(items)
        buttons = []
        for i, (label, fn) in enumerate(items):
            b = self.button([x+i*step, y, step-.008, .057], label, fn, i == active)
            buttons.append(b)
        return buttons

    def slider(self, x, y, width, name, maxval, val, step, fmt, callback):
        s = Slider(self.fig.add_axes([x, y, width, .029]), name, 0, maxval,
                   valinit=val, valstep=step, valfmt=fmt, color=AQUA,
                   track_color=LINE, handle_style={"facecolor":INK, "size":8})
        s.valtext.set_x(1.065)
        s.drawon = False
        s.on_changed(callback)
        self.widgets.append(s)
        return s

    def choice(self, x, y, w, names, key, current=0):
        self.values[key] = current

        def choose(i):
            self.values[key] = i
            for j, b in enumerate(btns):
                b.color = "#14414d" if i == j else PANEL
                b.ax.set_facecolor(b.color)
                b.label.set(color=AQUA if i == j else INK, weight="bold" if i == j else "normal")
            self.update()

        btns = self.row(x, y, w, [(n, lambda i=i: choose(i)) for i,n in enumerate(names)], current)
        return btns

    def graph(self, title, rect=(.282,.427,.373,.342)):
        ax = self.fig.add_axes(rect)
        ax.set_title(title, fontsize=11, weight="bold", pad=12, loc="left")
        ax.set_axisbelow(True)
        ax.grid(axis="y", color=LINE, lw=.7)
        return ax

    def bars(self, title, labels, compare=False):
        ax = self.graph(title)
        ax.set(ylim=(0,1.2), xlim=(-.5,len(labels)-.5))
        ax.set_xticks(range(len(labels)), labels)
        ax.set_yticks([0,.25,.5,.75,1], ["0%","25%","50%","75%","100%"])
        n = len(labels)
        x = np.arange(n)
        width = .30 if compare else .5
        base = ax.bar(x - (.16 if compare else 0), np.zeros(n), width, color=AQUA)
        if compare:
            obs = ax.bar(x+.16, np.zeros(n), width, color=PINK)
        texts = [ax.text(i, 0, "", fontsize=9, ha="center", weight="bold") for i in x]

        def draw(p, counts=None):
            for i, b in enumerate(base):
                b.set_height(p[i])
                h = p[i]
                if compare:
                    frac = counts[i]/sum(counts)
                    obs[i].set_height(frac)
                    h = max(h, frac)
                texts[i].set_text(str(counts[i]) if compare else pct(p[i]))
                texts[i].set_y(h+.042)
        return draw

    def metrics(self, labels, x=.695):
        self.info = []
        for i, s in enumerate(labels):
            y = .776-i*.106
            self.text(x, y, s.upper(), 8.6, MUTED, True)
            self.info.append(self.text(x, y-.045, "", 13, [AQUA,INK,LILAC,PINK][i], True))

    def report(self, *values):
        for obj, value in zip(self.info, values):
            obj.set_text(value)
        self.fig.canvas.draw_idle()

    def load(self, i):
        for w in self.widgets:
            w.disconnect_events()
        self.widgets.clear()
        self.fig.clear()
        self.page = i
        self.values = {}
        self.fig.add_artist(plt.Rectangle((0,0),.215,1,transform=self.fig.transFigure,
                                          facecolor=SIDE,zorder=-10))
        self.text(.02,.937, "QUANTUM", 15, AQUA, True)
        self.text(.02,.888, "PROTOCOL", 15, INK, True)
        self.text(.02,.823, "LABORATÓRIO  /  PYTHON", 8, MUTED, True)
        for j,title in enumerate(NAMES,1):
            self.button([.012,.732-(j-1)*.067,.191,.055],
                        f"{j:02d}    {title}",lambda j=j:self.load(j),i==j,True)
        self.button([.012,.107,.191,.057], "Recomeçar tela", lambda:self.load(i))
        self.export = self.button([.012,.035,.191,.057],"Salvar gráfico",self.save)
        self.text(.249,.937,NAMES[i-1],21,INK,True)
        self.text(.966,.94,"SIMULAÇÃO LOCAL",8.5,AQUA,True,ha="right")
        self.text(.25,.872,INTROS[i-1],10.4,MUTED)
        self.fig.add_artist(Line2D([.249,.97],[.172,.172],color=LINE,transform=self.fig.transFigure))
        question, answer = QUIZ[i-1]
        self.prompt = self.text(.25,.093,textwrap.fill(question,73),10.5,INK,True,linespacing=1.45)
        self.answer = False

        def reveal():
            self.answer = not self.answer
            self.prompt.set(text=textwrap.fill(answer,74) if self.answer else textwrap.fill(question,73),
                            color=AQUA if self.answer else INK, weight="normal" if self.answer else "bold")
            self.reveal.label.set_text("Ver pergunta" if self.answer else "Ver resposta")
            self.fig.canvas.draw_idle()

        self.reveal = self.button([.822,.062,.15,.062],"Ver resposta",reveal)
        getattr(self, f"screen{i}")()
        self.update()

    def save(self):
        path = Path.cwd() / "resultados"
        try:
            path.mkdir(exist_ok=True)
            file = path / f"qp_{self.page:02d}_{datetime.now():%Y%m%d_%H%M%S_%f}.png"
            self.export.label.set_text("Salvar gráfico")
            self.fig.savefig(file, dpi=185)
            print("PNG salvo em", file)
            self.export.label.set_text("PNG em resultados")
        except OSError as exc:
            self.export.label.set_text("Erro ao salvar")
            print("Falha na gravação", exc)
        self.fig.canvas.draw_idle()

    def sphere(self):
        ax = self.fig.add_axes([.248,.323,.416,.526], projection="3d",facecolor=BG)
        ax.set_axis_off()
        ax.set_proj_type("ortho")
        ax.view_init(elev=19, azim=32)
        ax.set(xlim=(-1.22,1.22),ylim=(-1.22,1.22),zlim=(-1.22,1.22))
        ax.set_box_aspect((1,1,1),zoom=1.53)
        u = np.linspace(0,2*np.pi,97)
        for v in np.linspace(0,np.pi,12,endpoint=False):
            ax.plot(np.cos(u)*np.cos(v),np.cos(u)*np.sin(v),np.sin(u),
                    color="#345274",alpha=.66,lw=.65)
        for v in np.linspace(-np.pi/2,np.pi/2,13)[1:-1]:
            ax.plot(np.cos(u)*np.cos(v),np.sin(u)*np.cos(v),np.full_like(u,np.sin(v)),
                    color=LILAC if abs(v)<1e-6 else "#345274",alpha=.72,lw=.75)
        for j, label in enumerate(["X", "Y", "Z  |0⟩"]):
            axis = np.eye(3)[j]
            ax.plot(*np.stack((-axis,axis*1.04),axis=1), color=MUTED, lw=1, ls="--")
            ax.text(*(axis*1.15),label,ha="center",va="center",weight="bold",color=INK)
        ax.text(0,0,-1.14,"|1⟩",ha="center",va="center",weight="bold")
        shaft, = ax.plot([],[],[],color=AQUA,lw=3.5,zorder=50)
        point, = ax.plot([],[],[],marker="o",color=AQUA,ms=10,mec=INK,zorder=51)
        guide, = ax.plot([],[],[],color=PINK,lw=1.3,ls="--",zorder=49)
        ax.scatter([0],[0],[0],s=15,c=INK)

        def draw(v):
            x,y,z = v
            shaft.set_data_3d([0,x],[0,y],[0,z])
            point.set_data_3d([x],[y],[z])
            guide.set_data_3d([x,x,0],[y,y,0],[z,0,0])
        return draw

    def screen1(self):
        draw = self.bars("Probabilidade e contagem observada",["Medir 0","Medir 1"],True)
        self.metrics(["Circuito","Previsão para 1","Contagem de 1","Amostra de 256"])
        self.text(.278,.346,"■  Teoria",10,AQUA)
        self.text(.418,.346,"■  Frequência observada",10,PINK)
        phase = self.slider(.32,.277,.235,"Fase",360,180,1,"%d°",lambda _:self.update())
        self.choice(.675,.268,.299,["Sem 2ª H","Com 2ª H"],"h",1)
        self.row(.25,.195,.724,[(f"{a}°",lambda a=a:phase.set_val(a)) for a in (0,90,180,360)]
                 + [("Medir de novo",lambda:self.update())])

        def update():
            h = self.values["h"]
            p = probabilities(one_qubit(phase.val,h))
            c = self.rng.multinomial(256,p)
            draw(p,c)
            self.report("H  →  P  →  H" if h else "H  →  P",pct(p[1]),f"{c[1]} de 256",pct(c[1]/256))
        self.update = update

    def screen2(self):
        draw = self.sphere()
        self.metrics(["Coordenadas (x, y, z)","P(0) na base Z","P(1) na base Z","Última ação"],.679)
        self.action = "Estado inicial"

        def adjust(_):
            self.action = "Ângulos θ e φ"
            self.update()

        theta = self.slider(.296,.284,.222,"θ",180,60,None,"%.1f°",adjust)
        phi = self.slider(.685,.284,.201,"φ",360,85,None,"%.1f°",adjust)

        def set_state(state,name):
            self.action=name
            for ctrl, val in zip([theta,phi], angles(state)):
                ctrl.eventson=False
                ctrl.set_val(val)
                ctrl.eventson=True
            self.update()

        def turn(axis):
            state = rotate(ket(theta.val,phi.val),axis)
            set_state(state,"+90° em " + axis)

        self.row(.248,.196,.731,[("|0⟩",lambda:set_state(ZERO,"Preparar |0⟩")),
                 ("|1⟩",lambda:set_state(X@ZERO,"Preparar |1⟩")),
                 ("|+⟩",lambda:set_state(H@ZERO,"Preparar |+⟩"))]
                 + [(f"{a} +90°",lambda a=a:turn(a)) for a in "XYZ"])

        def update():
            state = ket(theta.val,phi.val)
            v = bloch(density(state))
            draw(v)
            p = probabilities(state)
            self.report("   ".join(dec(a) for a in v), pct(p[0]), pct(p[1]), self.action)
        self.update = update

    def screen3(self):
        draw = self.bars("Probabilidade conjunta em Z",["00","01","10","11"])
        self.metrics(["Concorrência (0 a 1)","Pureza do qubit A","P(A = 1)","Estado do par"])
        angle = self.slider(.319,.282,.261,"θ",180,90,1,"%d°",lambda _:self.update())
        self.choice(.67,.268,.309,["Sem CNOT","Com CNOT"],"cnot",1)
        self.row(.249,.195,.73,[(f"θ = {a}°",lambda a=a:angle.set_val(a)) for a in (0,45,90,135,180)])

        def update():
            v=pair(angle.val,self.values["cnot"])
            p=probabilities(v)
            c,u=entanglement(v)
            draw(p)
            self.report(dec(c,3),dec(u,3),pct(p[2:].sum()),"Produto" if c<1e-10 else "Emaranhado")
        self.update=update

    def screen4(self):
        draw = self.bars("Resultados nas duas medições",["00","01","10","11"],True)
        self.text(.278,.34,"■  Teoria",10,AQUA)
        self.text(.417,.34,"■  256 pares medidos",10,PINK)
        self.metrics(["Estado de Bell","Base dos dois qubits","P(resultados iguais)","Pares iguais observados"])
        self.choice(.248,.257,.412,list(BELL),"bell")
        self.choice(.681,.257,.301,list("ZXY"),"basis")
        self.text(.25,.215,"0 indica o autovalor +1 e 1 indica −1 em cada base.",9,MUTED)
        self.button([.781,.19,.193,.05],"Medir de novo",lambda:self.update())

        def update():
            i=self.values["bell"]
            name=list(BELL)[i]
            b="ZXY"[self.values["basis"]]
            p=bell_probs(name,b)
            counts=self.rng.multinomial(256,p)
            draw(p,counts)
            formula=["(00 + 11)","(00 − 11)","(01 + 10)","(01 − 10)"][i]
            self.report(name+"   "+formula+" / √2", b+" ⊗ "+b,pct(p[0]+p[3]),f"{counts[0]+counts[3]} de 256")
        self.update=update

    def screen5(self):
        draw = self.bars("Fidelidade com o estado de entrada",["Antes da correção","Após a correção"])
        self.metrics(["Bits de Alice (a, b)","Probabilidade do ramo","Bob aplica na ordem","Fidelidade final"])
        theta = self.slider(.295,.292,.234,"θ",180,65,1,"%d°",lambda _:self.update())
        phi = self.slider(.687,.292,.202,"φ",360,40,1,"%d°",lambda _:self.update())
        branches=["00","01","10","11"]
        self.text(.25,.222,"Escolha os bits",10,MUTED)
        self.choice(.398,.195,.577,branches,"branch",3)

        def update():
            state = ket(theta.val,phi.val)
            i = self.values["branch"]
            p, before, after = teleport(state, branches[i])
            score = fidelity(state,after)
            draw([fidelity(state,before), score])
            self.report(branches[i],pct(p),["Identidade","X","Z","X e depois Z"][i],pct(score))
        self.update=update

    def screen6(self):
        labels=[f"{k:03b}" for k in range(8)]
        draw = self.bars("Probabilidade após a QFT",labels)
        self.metrics(["Ciclos de fase","Índice mais provável","Última medição","Erro vs. IFFT unitária"])
        self.text(.276,.337,"Rampa de fase negativa  •  convenção da QFT positiva",9,MUTED)
        cycles = self.slider(.329,.277,.443,"Ciclos",8,3,.125,"%.3f",lambda _:self.update())
        self.row(.248,.195,.73,[(f"{v:g}".replace(".",","),lambda v=v:cycles.set_val(v)) for v in (0,1,3,3.5,7)]
                 + [("Medir 1×",lambda:self.update())])

        def update():
            state=phase_ramp(cycles.val)
            output=qft(state)
            error=np.max(np.abs(output - np.fft.ifft(state,norm="ortho")))
            p=probabilities(output)
            draw(p)
            top=np.flatnonzero(np.isclose(p, p.max()))
            k=self.rng.choice(8,p=p)
            self.report(dec(cycles.val,3)," e ".join(map(str,top)),f"{k:03b}  (k = {k})",f"{error:.2e}")
        self.update=update

    def screen7(self):
        draw = self.sphere()
        self.metrics(["Coerência  2|ρ₀₁|","Pureza  Tr(ρ²)","P(1) em Z","P(+) em X"],.684)
        length = self.slider(.315,.287,.203,"t/T₂",6,1,.01,"%.2f",lambda _:self.update())
        theta = self.slider(.698,.287,.19,"θ",180,90,1,"%d°",lambda _:self.update())
        self.row(.249,.196,.728,[("t = 0",lambda:length.set_val(0)),("t = T₂",lambda:length.set_val(1)),
                 ("t = 5T₂",lambda:length.set_val(5)),("θ = 0°",lambda:theta.set_val(0)),
                 ("θ = 90°",lambda:theta.set_val(90))])

        def update():
            rho = dephase(ket(theta.val,0),length.val)
            v = bloch(rho)
            draw(v)
            self.report(dec(2*abs(rho[0,1]),3),dec(purity(rho),3),pct(rho[1,1].real),pct((1+v[0])/2))
        self.update=update

    def screen8(self):
        draw = self.bars("Fidelidade do estado lógico",["Com erro","Após tentativa"])
        self.metrics(["Paridades  1–2  /  2–3","Correção indicada","Fidelidade final","Diagnóstico"])
        self.text(.25,.298,"Entrada",10,MUTED)
        states = [ZERO, X@ZERO, H@ZERO, ket(90,90), ket(65,40)]
        self.choice(.353,.269,.624,["|0⟩","|1⟩","|+⟩","|+i⟩","|ψ⟩"],"state")
        self.text(.25,.222,"Erro",10,MUTED)
        self.choice(.353,.194,.624,["Nenhum","X₁","X₂","X₃","X₁X₂","Z₁"],"error",2)

        def update():
            i=self.values["error"]
            syn,c,before,after=repetition(states[self.values["state"]],[(),(1,),(2,),(3,),(1,2),()][i],i==5)
            draw([before,after])
            status=["Sem erro","X corrigido","X corrigido","X corrigido","X lógico residual","Z não detectado"][i]
            self.report(syn, "X"+str(c) if c else "Nenhuma",pct(after),status)
        self.update=update

    def screen9(self):
        graph = self.graph("Correlação CHSH   /   S por ângulo")
        graph.set(xlim=(-2, 92), ylim=(-.45, 3.52))
        graph.set_xticks([0, 15, 30, 45, 60, 75, 90])
        graph.set_yticks([0, 1, 2, np.sqrt(8)], ["0", "1", "2", "2√2"])
        graph.axhline(2, ls="--", lw=1.2, color=GOLD)
        graph.axhspan(2, np.sqrt(8), color=AQUA, alpha=.065)
        grid = np.linspace(0, 90, 181)
        theory, = graph.plot(grid, np.zeros_like(grid), lw=2, color=AQUA)
        mark, = graph.plot([], [], "o", ms=7, color=PINK)
        ci, = graph.plot([], [], lw=2, color=PINK, marker="_", ms=9)
        self.text(.27, .345, "━ Teoria", 9, AQUA)
        self.text(.38, .345, "● Amostra e IC", 9, PINK)
        self.text(.528, .345, "– Limite local", 9, GOLD)
        self.metrics(["S teórico", "S observado", "IC 95% de Hoeffding", "Comparação teórica"])
        a = self.slider(.31, .283, .223, "β", 90, 45, 1, "%d°", lambda _: self.update())
        v = self.slider(.752, .283, .135, "Visibilidade", 1, 1, .01, "%.2f", lambda _: self.update())
        self.choice(.25, .196, .228, ["Φ+", "Mistura"], "source")
        self.choice(.485, .196, .316, ["64", "256", "4096"], "size", 1)
        self.button([.807, .196, .162, .057], "Medir de novo", lambda: self.update())
        self.text(.69, .352, "N por par de ajustes  •  total = 4N", 9, MUTED)

        def update():
            model = ("bell", "mixture")[self.values["source"]]
            n = (64, 256, 4096)[self.values["size"]]
            run = simulate(model, v.val, a.val, n, 1, self.rng)
            score, sample = run.s, float(run.estimates[0])
            low, high = sample - radius(n), sample + radius(n)
            theory.set_ydata(analytic(model, v.val, grid))
            graph.set_ylim(min(-.45, low-.12), max(3.52, high+.12))
            mark.set_data([a.val], [sample])
            ci.set_data([a.val, a.val], [low, high])
            status = "Acima de 2" if abs(score) > 2 + 1e-12 else "No limite ou abaixo"
            self.report(dec(score, 3), dec(sample, 3), f"[{dec(low)}  a  {dec(high)}]", status)
        self.update = update
