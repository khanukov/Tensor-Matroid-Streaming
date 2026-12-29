# Two numerical examples for the triangle

These examples use the notation of [the manuscript](../paper/main.tex). They illustrate sufficient choices in two proofs for the binary triangle. Neither threshold is necessary. Count $t$ after any factors reserved for the spanning-complement promise. Both examples have $\varepsilon=1/3$ and $\gamma=1/3$. Run `python3 -B checks/schedule_checks.py` to reproduce the [numerical checks](schedule_checks.log).

## One pass

In §5.4 take $t\ge120000$, $N_0=\lceil0.48t\rceil$, $L=2^{36}$, $d=600$, $g=\lfloor t/120000\rfloor$, $n=238g$, $\alpha=1/40$ and $\tau=1/5$.

Hoeffding gives $\omega\ge1-\exp(-0.0008t)>0.99$. The number of columns, including anchors, satisfies $k+2=838g+602\le1440g\le N_0/40$. The bias parameter is $A_0=1/128$. Lemma 4 with $\zeta=0$ gives $\sigma>0.2062$, so

$$
\beta\le\frac{2^{-36\cdot0.2062}}{0.99\cdot0.8},\qquad
\eta\le 2\sqrt{\beta+2/128}+\binom{57600}2^{-1/2}<0.3033.
$$

Thus $\gamma-\eta>0.03$. Using $g\ge t/240000$ and $M\ge0.099 D_0/t$ in Lemma 8 gives

$$
S\ge\frac{0.099\cdot238\cdot0.03^2}{240000^2\,(2\ln 2)(2^{37}+1)}D_0t
\ge2^{-79}D_0t.
$$

## One permutation repeated any number of times

Use §7 with $q=1$, $\delta=1$, $t\ge19129$ and $L=2^{20}$. Here $\lambda=1/2$. We change the packing and acceptance cutoffs, so the calculation is separate from the general sufficient constants of Theorem 2.

- **Packing.** With $\zeta=1/5$, Lemma 4 gives $\sigma=\ln(10/7)/(2\ln(25/8))$ and $L^{-\sigma}<0.1143$. The mean number of available directions is $t/10$. The probability of fewer than $t/11$ is at most $\exp(-t/2420)<0.0004$ by Chernoff. By Markov the fraction of templates with conditional mean collision rate above $0.1166$ is at most $0.1143/0.1166$. Their sum is below one. Keep one good template per qualifying word and one checksum class to obtain $\Omega(2^t/t)$ centers.
- **Tape and placement.** Each retained center has $\Pr[d_i>0.44]\le0.1166/0.44=0.265$. Since $1/3-0.265-1/16>0$, fix a tape and placement with a positive fraction of centers satisfying $g_i\ge1/16$ and $d_i\le0.44$.
- **Colors.** At these centers $\mathbb E P_A P_B\ge0.14$. Each address visits at most one chunk, so $P_A+P_B=1$, even for unvisited addresses. Colorings with $\min P_c<1/6$ contribute at most $5/36<0.14$. Some fixed coloring therefore retains a product sum of order $M$.
- **Error.** Choose $k$ maximal with $k+\lceil\log_2(k+1)\rceil\le t/11$. Since $19129=11(1728+11)$ we have $k\ge1728$, $b\ge576$ and $b\lambda\ge288$. Thus $r\ge32$. At defect one the fallback and kernel comparison cost at most $2^{-192}+2\exp(-288/66)+2^{1-31}<1/32$ in total variation. Acceptance drops by at least $1/32$. Replacing $\gamma/8$ by $1/64$ in the output randomization gives advantage at least $1/256$.

Lemma 15 now yields $p(S+1)=\Omega(t2^t)$.

The script uses integer or rational arithmetic for algebraic comparisons and floating point for logarithms, tails and rounded inequalities.
