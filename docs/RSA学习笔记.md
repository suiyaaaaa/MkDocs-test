> 重新复习一下基础的 RSA，便于后续的学习

很强的大佬！总结的非常全！！！
[RSA - Lazzaro](https://lazzzaro.github.io/2020/05/06/crypto-RSA/)

# 基本原理

## 公钥和私钥

1. 随机生成两个大质数 `p` 和 `q`，计算 $N=p\times q$
2. 根据**欧拉函数**得到 $\varphi(N)=(p-1)\times(q-1)$
3. 选择一个小于 N 的整数 e，且 `gcd(e,N)==1`，求得 e 关于模 $\varphi(n)$ 的**模逆元 d**，有：$ed \equiv 1 \pmod{\varphi(N)}$

其中 `(N,e)` 是**公钥**，而 `(N,d)` 是**私钥**

## 加密和解密

假定密文为**整数 m**，**加密过程**为：

$$
c\equiv m^e\pmod N \tag{1}
$$

获得**模逆元 d** 的过程为：

$$
d\equiv e^{-1}\pmod{\varphi(N)}
$$

**解密过程**为：

$$
m\equiv c^d\pmod N
$$

## 证明

已知密文 $c=m^e\pmod N$，带入解密过程为：

$$
m\equiv m^{ed}\pmod N \tag{*}
$$

而 ed 本身满足：

$$
ed \equiv 1 \pmod{\varphi(N)}
$$

即：

$$
ed-k\varphi(N)=1\\
ed=k\varphi(N)+1
$$

带入 `(*)` 式，整理得到：

$$
m^{k\varphi(N)+1}\equiv m\pmod N \tag{1}
$$

即证明上式成立。

**第一种情况**，`gcd(m,N)!=1`，根据**费马小定理**：

$$
m^{p-1}\equiv 1 \pmod p
$$

同时 $(p-1)|\varphi(N)$，则：

$$
m^{\varphi(N)}\equiv 1 \pmod p
$$

带入 `(1)` 得到：

$$
m^{k\varphi(N)+1}=m\cdot\left(m^{\varphi(N)}\right)^k\equiv m\cdot 1^k\equiv m\pmod p
$$

**第二种情况**，`gcd(m,N)==1`，此时：

$$
m\equiv 0\pmod p
$$

代入得：

$$
m^{k\varphi(N)+1}\equiv m\pmod p
$$

上述两种情况对 q 同理，得到：

$$
\begin{align}
m^{k\varphi(N)+1} \equiv m \pmod p \tag{1}\\
m^{k\varphi(N)+1} \equiv m \pmod q \tag{2}
\end{align}
$$

根据**中国剩余定理**，得到：

$$
m^{k\varphi(N)+1} \equiv m \pmod N
$$

证毕

# 选择密文攻击

> 这里使用智邮二面的题目来入门**选择密文攻击**。如下：

已知某 RSA 的公钥为 (n,e)，私钥为 (n,d)，满足：

$$
ed\equiv 1\pmod{\varphi(n)}
$$

对于整数 m，教科书 RSA 加密满足：

$$
c=m^e\pmod n\\
m=c^d\pmod n
$$

假设攻击者不知道私钥 d，但能够获得密文 c，且可以修改信道中的密文。

攻击者任选一个满足 gcd(r,n)=1 的整数 r，构造新的密文：

$$
c'=c\cdot r^e \pmod n \tag{*}
$$

依据给出的方向分析，如下：

已知：

$$
c=m^e\pmod n
$$

带入 (\*) 式得：

$$
c'=(mr)^e\pmod n
$$

对 `c'` 解密得到：

$$
m'=(mr)^{ed}\pmod n \tag{1}
$$

同时我们知道：

$$
ed\equiv 1\pmod{\varphi(n)}
$$

变换一下得到：

$$
ed=k\varphi(n)+1
$$

带入 `(1)` 式得到：

$$
m'=(mr)^{k\varphi(n)+1}\pmod n \tag{2}
$$

这里引入**欧拉定理**，如下：

$$
a^{\varphi(n)}\equiv1\pmod n
$$

也就是说：

$$
(mr)^{k\varphi(n)}\equiv1\pmod n
$$

带入 `(2)` 式可得：

$$
m'=mr\pmod n
$$

然后利用模逆元的知识变换得到：

$$
m=m'r^{-1}\pmod n
$$

注意到，想要得到明文 `m`，只需要我们构造出的已知的明文 `m'` 和已知的密文 `r` 的模逆即可。也就是说，**攻击者还原了被加密的密文 m**

上述也证明了教科书 RSA 是**不安全的**，在实际的应用中，也必须进行**填充**处理，例如：

- **OAEP**（Optimal Asymmetric Encryption Padding）
- **PKCS#1 v1.5**，但现在也被认为是不安全的（即能被 Bleichenbacher 攻击攻破）

# 连分数分解

## ZYCTF | 你的 D 太小了

```python
[*] 这 e 大得不正常啊
n = 139876713730007196026434176789500026576769749314913182760974356374683220985374822850398600216017199869685233453480607939105830798796346114022205643231654159085969285618687237650498245251284854173330768627180873989368324661559153541135617616754519930169724543081785791928320574853041723666443407480579037900039
e = 85531201833010833094545284002398883577663493461294159146203436803672356560088906692043774479358049815940712451815508706286742864613837436925172378917589001265927175777093045307591820711854116482099559403391857766537271366826048820158919684351900359954786919741472763154282131365977264059687809076324408458571
c = 72197672243763203078540009051138001555774641890485760178874903809940072992604303791410214528393140608937729470910715082339868800418836030363380319432540156562243350806924071407229490115699123306006120301695930500029220992471561959943618428142624738754571086279511149381036018380158933590136714540676621774562
```

连分数攻击，即 **Wiener 攻击**，对于**解密指数 d 很小**时有效果。

下面是 `Wiener 攻击` 的条件：

- e 过大或是过小
- $d<\frac{1}{3}N^{\frac{1}{4}}$ 时，给定公钥 (N,e)

原理：

RSA 的私钥 d 和公钥 e、模数 N 之间存在基本关系：

$$
ed\equiv 1\pmod{\varphi(n)}
$$

变换得到：

$$
ed=k\varphi(n)+1
$$

同时除以 $d\cdot \varphi(n)$ 得到：

$$
\frac{e}{\varphi(n)}=\frac{k}{d}+\frac{1}{d\varphi(n)}
$$

移项得到：

$$
\left|\frac{e}{\varphi(n)}-\frac{k}{d}\right|=\frac{1}{d\varphi(n)}
$$

这里将 $\varphi(n)$ 近似为 `n`，得到：

$$
\left|\frac{e}{n}-\frac{k}{d}\right|=\frac{1}{dn}
$$

根据 **Legendre 定理**，如果一个有理数 $\frac{k}{d}$ 满足 $\left|\frac{e}{n}-\frac{k}{d}\right|<\frac{1}{2d^2}$，那么它一定是 $\frac{e}{n}$ 的连分数展开的一个**渐进分数（convergent）**。

Wiener 证明，当私钥 $d<\frac{1}{3}N^{\frac{1}{4}}$ 时，上述不等式成立。因此，攻击者只需要计算 $\frac{e}{n}$ 的连分数展开，然后逐一检查每个**渐进分数**是否就是私钥即可。

话说，什么是连分数……？这里（简单连分数）>> [[#^879e74]]

回到 Wiener 攻击，我们已经得到**渐进分数的递推公式**了

还有一步，怎么得到 $\frac{e}{n}$ 的**系数列表**？使用**辗转相除法**即可。对于一个分数，每一步的商就是对应的**连分数系数**。

举个例子：

```text
48 ÷ 18 = 2 余 12     → 商 2，余 12
18 ÷ 12 = 1 余 6      → 商 1，余 6
12 ÷ 6  = 2 余 0      → 商 2，余 0
```

当余数为 0 时停止，收集所有商即可。下面使用 python 实现：

```python
p=e
q=n
a=[]
while q:
    a.append(p//q)
    p,q=q,p%q
print(a)
#这里p和q同步更新,就不需要额外设置变量了.同时q在最后也是上一步的余数,作为while的判断参数也是等效的
```

最后是**判断部分**，如下：

由基本关系可以得到：

$$
\frac{ed-1}{k}=\varphi(n)
$$

这里的 $\varphi(n)$ 必须是**整数**，那么第一个判断就是：

```python
if (e*d-1)%k==0:
    phi=(e*d-1)//k
```

这里已经可以算出一个可能的 $\varphi(n)$ 了。根据：

$$
\varphi(n)=(p-1)(q-1)=pq-(p+q)+1=n-(p+q)+1
$$

有：

$$
p+q=n+1-\varphi(n) \tag{*}
$$

构造一个**二次方程**：

$$
x^2-(p+q)x+pq=0\\
x^2-(p+q)x+n=0
$$

p 和 q 就是这个方程的两个根，结合 (\*) 式得到：

$$
x^2-\left(n+1-\varphi(n)\right)x+n=0
$$

同理，p 和 q 就是上述方程的两个根。通过判别式就可以得到：

$$
\Delta=\left(n+1-\varphi(n)\right)^2-4n
$$

python 实现：

```python
disc=(n+1-phi)**2-4*n
if(disc>0):
    #最后一步
```

判别式大于零，就进入最后一步：判断 p 和 q 是否满足 $pq==n$ 即可！
python 实现：

```python
s=isqrt(disc)
p_0=((n+1-phi)+s)//2
q_0=((n+1-phi)-s)//2
if(p_0*q_0==n):
    #成功!
```

整合一下就是：

```python
if (e*d-1)%k==0:
    phi=(e*d-1)//k
    disc=(n+1-phi)**2-4*n
    if(disc>0):
        s=isqrt(disc)
        p_0=((n+1-phi)+s)//2
        q_0=((n+1-phi)-s)//2
        if(p_0*q_0==n):
            return p_0,q_0
```

还有就是前面得到**渐进分数**的 python 实现：

```python
p_prev2,p_prev1=0,1
q_prev2,q_prev1=1,0
for ak in a:
    pk=ak*p_prev1+p_prev2
    qk=ak*q_prev1+q_prev2
    k,d=pk,qk
    p_prev2, p_prev1 = p_prev1,pk
    q_prev2, q_prev1 = q_prev1,qk
```

全部整合起来就是：

```python
from math import isqrt

from Crypto.Util.number import long_to_bytes

n = 139876713730007196026434176789500026576769749314913182760974356374683220985374822850398600216017199869685233453480607939105830798796346114022205643231654159085969285618687237650498245251284854173330768627180873989368324661559153541135617616754519930169724543081785791928320574853041723666443407480579037900039
e = 85531201833010833094545284002398883577663493461294159146203436803672356560088906692043774479358049815940712451815508706286742864613837436925172378917589001265927175777093045307591820711854116482099559403391857766537271366826048820158919684351900359954786919741472763154282131365977264059687809076324408458571
c = 72197672243763203078540009051138001555774641890485760178874903809940072992604303791410214528393140608937729470910715082339868800418836030363380319432540156562243350806924071407229490115699123306006120301695930500029220992471561959943618428142624738754571086279511149381036018380158933590136714540676621774562
p=e
q=n
a=[]
while q:
    a.append(p//q)
    p,q=q,p%q
print(a)

p_prev2,p_prev1=0,1
q_prev2,q_prev1=1,0
for ak in a:
    pk=ak*p_prev1+p_prev2
    qk=ak*q_prev1+q_prev2
    k,d=pk,qk
    p_prev2, p_prev1 = p_prev1,pk
    q_prev2, q_prev1 = q_prev1,qk

    if k == 0:  #这里，由于一开始的第一个连分数系数是0，导致k=0出现除零异常。有就跳过即可
        continue

    if (e * d - 1) % k == 0:
        phi = (e * d - 1) // k
        disc = (n + 1 - phi) ** 2 - 4 * n
        if (disc > 0):
            s = isqrt(disc)
            p_0 = ((n + 1 - phi) + s) // 2
            q_0 = ((n + 1 - phi) - s) // 2
            if (p_0 * q_0 == n):
                m=pow(c,d,n)
                print(long_to_bytes(m))
```

输出：

```
b'zypc{ad5aeefa-6606-4a71-baf6-179c5ed060a9}'
```

吃个饭估计就忘光了……

## 简单连分数

^879e74

形如：

$$
a_1+\frac{b_1}{a_2+\frac{b_2}{a_3+\frac{b_3}{a_4+...}}}
$$

被称为**连分数**，而下面的：

$$
a_1+\frac{1}{a_2+\frac{1}{a_3+\frac{1}{a_4+...}}}
$$

则被称作**简单连分数**。其中分为**有限简单连分数**以及**无限简单连分数**。其中 $a_1$ 到 $a_k$ 都是整数。

我们定义：

$$
[a_1,a_2,a_3,\dots,a_k]=a_1+\frac{1}{a_2+\frac{1}{a_3+\frac{1}{\ddots+\frac{1}{a_k}}}}
$$

称上式为简单连分数 $[a_1,a_2,a_3,\dots,a_k]$ 的第 k 个**渐进分数**

对于无限简单连分数，记：

$$
[a_1,a_2,a_3,\dots,a_k]=\frac{p_k}{q_k}
$$

为了得到渐进分数的递推式，先列出前面几项：

$$
\frac{p_1}{q_1}=\frac{a_1}{1}\\
\frac{p_2}{q_2}=a_1+\frac{1}{a_2}=\frac{a_1a_2+1}{a_2}\\
\frac{p_3}{q_3}=a_1+\frac{1}{a_2+\frac{1}{a_3}}=\frac{a_3(a_1a_2+1)+a_1}{a_2a_3+1}\\
$$

好像有点不太明显，如果再加两项呢（貌似不能这么写）？

$$
\begin{gather}
\frac{p_{-1}}{q_{-1}}=\frac{0}{1}\\
\frac{p_0}{q_0}=\frac{1}{0}\\
\frac{p_1}{q_1}=\frac{a_1}{1}\\
\frac{p_2}{q_2}=a_1+\frac{1}{a_2}=\frac{a_1a_2+1}{a_2}\\
\frac{p_3}{q_3}=a_1+\frac{1}{a_2+\frac{1}{a_3}}=\frac{a_3(a_1a_2+1)+a_1}{a_2a_3+1}\\
\end{gather}
$$

这么写的目的是得到使得**递推公式**看上去更加直观：

$$
p_k=a_kp_{k-1}+p_{k-2}\\
q_k=a_kq_{k-1}+q_{k-2}
$$

如果去掉前面 k=-1 和 k=0 两项，还需要满足 k>=3

# Coppersmith 攻击

给格密码部分开个头：**格密码是什么？**

不知道喵

## ZYCTF | COPPER!!!

> 附件：task.py
>
> Coppersmith 是一种用来求解多项式方程小根的方法

题目的 task.py 如下：

```python
from Crypto.Util.number import bytes_to_long, getPrime
from secret import flag


m = bytes_to_long(flag)

p = getPrime(512)
q = getPrime(512)
n = p * q
e = 65537
c = pow(m, e, n)

print(f"n = {n}")
print(f"c = {c}")
print(f"gift = {p >> 242 << 242}")

# n = 140327665931428241706507247511826886093740217602461830887409831500907969733799184229464348140160717878309720399630609215454541244678351056811787417196168382507927421098335348193151253309598658732867196073226290597125288893904368001961122132820607200984760479764946667413007554875074320153039722778153742311461
# c = 74995704456616820719100690057322421247346194574347593684166139608717332377476192115661760565358462457408691247204954542529153656305113007784985375119964290114236210309445462433459829367216332501983787074197719310702291526862513283453963097700207339607157037260835500137765970074635321455786959911253844517767
# gift = 10624933113294618279573202784441760013655396375905613681685286099208112761702666800205202039706203159304470097907734264202015597857475766737342007968006144

```

看似是正常的 RSA，但是 n 的因子 p 却缺失了它的低 242 位：左移丢失 242 位，右移使得原来的 242 位**全部变成了 0**。因此可以得到：

$$
p=gift+x
$$

p 是 n 的一个**根**，于是我们的目的就是根据已知的 n 和有关 p 的表达式，计算出一些**大概**的 p，再验证他们是否是真的 p（n%p==0）。这就是 Coppersmith 算法，在 sagemath 官方网页中是这么说的：

> Let **N** be the characteristic of the base ring this polynomial is defined over. This method returns small roots of this polynomial **modulo some factor b of N**, with the constraint that **b ≥ N^beta**.

翻译过来就是：

> **设 N 是这个多项式所定义的基础环的特征。此方法返回该多项式在 N 的某个因子 b 模下的小根，约束条件是 b ≥ N^beta。**

只要我们给 `p=gift+x` 上几层**约束**，类似与前面的 [>>py打包与z3约束求解](####>>py打包与z3约束求解)。

基于多项式 `f=gift+x` 是有**肯定**一个较小的根的，我们可以使用 sage 中的 `small_roots()` 工具来求解，依据现在已知的信息可以得到：

- 作为多项式的根，x 是**小于** `2^242` 的
- 作为 n 的一个因子，p 是在 `n^0.5` 附近的

于是代码部分就像这样：

```py
roots = f.small_roots(X=2^kbits, beta=beta, epsilon=eps)
```

`kbits` 的值为 242，表示这个根 x 最大不会超过 `2^kbits`；`beta` 表示这个 p 的占比，占 n 的 `^beta`，比如 `beta=0.5` 代表**至少 p 的大小是 n 开二次方**。而 `epsilon` 代表 `small_roots()` 在计算时的精度，这个值越小，计算的越精确，至少在 `0.03` 左右。

避免由于模糊的约束导致的反复修改，我们可以使用嵌套 for 循环，在不同的 beta 和 epsilon 下计算，即：

```py
for beta in [0.49, 0.48, 0.45, 0.40]:
    for eps in [0.05, 0.03, 0.02, 0.01]:
        roots = f.small_roots(X=2^kbits, beta=beta, epsilon=eps)
```

然后是构建计算的**环境**，先创建一个**多项式环（PolynomialRing）**：

```py
PR.<x> = PolynomialRing(Zmod(n))
```

目的是搭建一个**模 n** 的环境，以及定义一个未知数 `x`。

接下来是定义 f，他是由一个同余式转化而来的，即：

$$
p=gift+x\equiv 0 \pmod p
$$

因为 gift+x 就等于 p，所以显然成立。

最后是判断和输出。判断这个 p 是否为我们要的 p（n%p==0?），找到了就输出 p。

代码如下~

```py
from sage.all import *

n = 140327665931428241706507247511826886093740217602461830887409831500907969733799184229464348140160717878309720399630609215454541244678351056811787417196168382507927421098335348193151253309598658732867196073226290597125288893904368001961122132820607200984760479764946667413007554875074320153039722778153742311461
gift = 10624933113294618279573202784441760013655396375905613681685286099208112761702666800205202039706203159304470097907734264202015597857475766737342007968006144

kbits = 242
PR.<x> = PolynomialRing(Zmod(n))
f = gift + x

for beta in [0.49, 0.48, 0.45, 0.40]:
    for eps in [0.05, 0.03, 0.02, 0.01]:
        roots = f.small_roots(X=2^kbits, beta=beta, epsilon=eps)
        for r in roots:
            p = gift + int(r)
            if n % p == 0:
                print("找到啦啦啦")
                print("p =", p)
                exit()
```

# 广播攻击（Håstad's Broadcast Attack）

一种针对于 RSA 中的小指数 e 的攻击

先举一个很简单的例子：

```python
import gmpy2
from Crypto.Util.number import long_to_bytes

n=112896994094913270098070677396564370704694895431012576975357522727462774587867013801105192423730520519198131490657287068619190894111267653742493928206902431239975788123542280278906631163485323714761024613164770592805221255938383276660556203739651565998359224842876112175441863890347986976116228223261556418123
c=883853740001170114547405185083520866092697
e=3

m,exact=gmpy2.iroot(c,3)
print(long_to_bytes(m))
```

输出：

```text
b'WHOAMI'
```

原理很简单：

RSA 加密如下：

$$
c=m^e\pmod n
$$

一般来说，$m^e$ 是一个相当大的数；但当 e 很小时，小到满足 $m^e<n$，那么就有：

$$
c=m^e
$$

只需要知道 c 就可以恢复出 m。

**广播攻击**是什么？

如果攻击者可以得到同一个 m 在不同模数下的密文，就可以利用**中国剩余定理**将多个同余方程合并，得到一个新的同余式，如下：

$$
x\equiv c_i \pmod {N_i} ,i=1,2,\cdots k
$$

得到**唯一解**：

$$
x\equiv m^e \pmod {N_1N_2\cdots N_k}
$$

话说，中国剩余定理是什么……？

```python
from sympy.ntheory.modular import crt
#模数列表，余数列表
crt([],[])
```

## 26 班超杯决赛 | 旧机房的相邻回执

附件

```
# 旧机房三份回执 · RSA 广播参数
# c = m^3 mod n
e = 3
n1 = 82d943c4d890804e77c009facdcb350c1f21233cd9df8eb9369275ebf2cfcc6645c1a1c1b8359c14be4f0c3d1871a7f503def409f28b089a0a201bfe063845a7
c1 = 4e4707dc1acb1caee83ddf7ed2beedfc4237b9fc41b57b52b466f0a7c402bbe8661a74de0c6fc4f62bac4d6b9bd57f3a685ef7b6661a5632a8b81ebfddd30b00
n2 = 65561ff58aa4408e7ec81c123708af367de6724fff37d2c7342c43240a957ab8ca04b40c3cc42fe6bccfc8dcec5d1e1f1214d2474b859497ae40a3a4c6a3e405
c2 = 6c1fbb4fc90a39cc29b50681ac46bd62e745b6cc20d39462ac259c265d9cca096e4766c9a40f89bfb0d82d0ec850603ac0b03dfd1ddd4973d6029b216affb4e
n3 = 6f9023141e603e89d165beca20d2ed336f19462c83d4148564fb3052c18ce8bcc5f0f8b0530eaa8333ba19641ca9dbf6c2b81169a8770cdb5969fae4505398d5
c3 = d47f8a776bdae9d09f9408ca02b9fc60e3dee08d77433720a0436252ed3da5d0315bbc0b72c145326d09bb046f94e7e05953ccbf0b28abc92841ff763b2611a
```

目的就是得到三个同余方程，合并，计算唯一解，最后开方。

方程如下：

$$
\begin{gather}
m^3\equiv c_1\pmod {n_1}\\
m^3\equiv c_2\pmod {n_2}\\
m^3\equiv c_3\pmod {n_3}\\
\end{gather}
$$

然后计算公钥的积：

$$
\begin{gather}
N=n_1\cdot n_2 \cdot n_3\\
m_1=\frac{N}{n_1}\\
m_2=\frac{N}{n_2}\\
m_3=\frac{N}{n_3}\\
\end{gather}
$$

然后计算各自在对应的公钥下的模逆：

$$
m_1^{-1}m_1\equiv 1\pmod{n_1}\\
m_2^{-1}m_2\equiv 1\pmod{n_2}\\
m_3^{-1}m_3\equiv 1\pmod{n_3}\\
$$

得到 $m_1^{-1}$，$m_2^{-1}$，$m_3^{-1}$ 后，计算：

$$
v_1=m_1m_1^{-1}\\
v_2=m_2m_2^{-1}\\
v_3=m_3m_3^{-1}\\
$$

最后得到唯一解 $m^3$：

$$
m^3=c_1v_1+c_2v_2+c_3v_3
$$

不要忘了给 $m^3$ 取模 N 后再开三次方根。

程序如下：

```python
import gmpy2
from Crypto.Util.number import long_to_bytes

e = 3
n1 = 0x82d943c4d890804e77c009facdcb350c1f21233cd9df8eb9369275ebf2cfcc6645c1a1c1b8359c14be4f0c3d1871a7f503def409f28b089a0a201bfe063845a7
c1 = 0x4e4707dc1acb1caee83ddf7ed2beedfc4237b9fc41b57b52b466f0a7c402bbe8661a74de0c6fc4f62bac4d6b9bd57f3a685ef7b6661a5632a8b81ebfddd30b00
n2 = 0x65561ff58aa4408e7ec81c123708af367de6724fff37d2c7342c43240a957ab8ca04b40c3cc42fe6bccfc8dcec5d1e1f1214d2474b859497ae40a3a4c6a3e405
c2 = 0x6c1fbb4fc90a39cc29b50681ac46bd62e745b6cc20d39462ac259c265d9cca096e4766c9a40f89bfb0d82d0ec850603ac0b03dfd1ddd4973d6029b216affb4e
n3 = 0x6f9023141e603e89d165beca20d2ed336f19462c83d4148564fb3052c18ce8bcc5f0f8b0530eaa8333ba19641ca9dbf6c2b81169a8770cdb5969fae4505398d5
c3 = 0xd47f8a776bdae9d09f9408ca02b9fc60e3dee08d77433720a0436252ed3da5d0315bbc0b72c145326d09bb046f94e7e05953ccbf0b28abc92841ff763b2611a

N = n1 * n2 * n3

m1 = N // n1
m2 = N // n2
m3 = N // n3

y1 = pow(m1, -1, n1)
y2 = pow(m2, -1, n2)
y3 = pow(m3, -1, n3)

c_1 = m1 * y1
c_2 = m2 * y2
c_3 = m3 * y3

m = (c1*c_1 + c2*c_2 + c3*c_3) % N

x, exact = gmpy2.iroot(m, e)

print(long_to_bytes(int(x)))
print(exact)
```

有关中国剩余定理的证明放在初等数论那一章节讲解。

# 费马分解

**费马分解（fermat's factorization method）可以将合数分解为两个因数的乘积**，设有一个整数 n，有：

$$
n=a^2-b^2\\
n=(a+b)(a-b)
$$

设 p,q，有：

$$
\begin{cases}
p=a+b\\
q=a-b
\end{cases}
$$

即：

$$
\begin{cases}
a=\frac{p+q}{2}\\
b=\frac{p-q}{2}
\end{cases}
$$

假设 p 和 q 非常接近，则需证明：

$$
b^2=a^2-n
$$

成立即可，或是：$b^2$ 是一个完全平方数即可

a 从哪里开始取值，如下需要满足：

$$
b^2=a^2-n>0\\
a>\sqrt{n}
$$

即：**从 $a=\lceil \sqrt{n} \rceil$ 开始，依次判断 $b^2=a^2-n$ 是否完全平方**

## moectf | 密码技术能力提升 | rsa1

```python
from Crypto.Util.number import*
from sympy import nextprime
from flag import flag
m = bytes_to_long(flag)
p = getPrime(512)

q = nextprime(p)

N = p*q
phi_N = (p-1)*(q-1)
e = 65537
assert GCD(e,phi_N) == 1
d = pow(e,-1,phi_N)
c = pow(m,e,N)
print(f'{c = }')
print(f'{N = }')

'''
c = 24694587387650920645996270549211207170638993154632740677659084672997106533269276167283114218006415216641778758173753050155613881125870891753812944825531433039125347447982352594932373137761585259271639546067263493692092183112083130016947631246281337375914696856286638623891178019397226234217383695239175194718
N = 47962015206855458418156612725688458795417626954963597347756764792325394700898782582998766219844198304624745810354449960976267092231860696089438097898628350928536758251238231355081269322175805806583435953523659093358712086737791909740621824243858233262611396937190733869654279420922758507262756820538256710701
'''
```

使用 python 实现费马分解：
注：python 库 `math` 中的 `isqrt()` 是向下取整

```python
from math import isqrt

from Crypto.Util.number import *

c = 24694587387650920645996270549211207170638993154632740677659084672997106533269276167283114218006415216641778758173753050155613881125870891753812944825531433039125347447982352594932373137761585259271639546067263493692092183112083130016947631246281337375914696856286638623891178019397226234217383695239175194718
N = 47962015206855458418156612725688458795417626954963597347756764792325394700898782582998766219844198304624745810354449960976267092231860696089438097898628350928536758251238231355081269322175805806583435953523659093358712086737791909740621824243858233262611396937190733869654279420922758507262756820538256710701
e = 65537

a=isqrt(N)+1
while(1):
    b2=a**2-N
    if(b2==isqrt(b2)**2):
        b=isqrt(b2)
        p=a+b
        q=a-b
        print(f'p={p},q={q}')
        phi=(p-1)*(q-1)
        d=pow(e,-1,phi)
        m=pow(c,d,N)
        print(long_to_bytes(m))
        break
    a+=1
```

输出：

```text
p=6925461371407356165512476271965868917165025674334778340812557040158113952052408447167524762670712879684819882741049940842083092158662576506113176951255859,q=6925461371407356165512476271965868917165025674334778340812557040158113952052408447167524762670712879684819882741049940842083092158662576506113176951255839
b'hello'
```

# 共模攻击

同一个模数 n 被用于加密同一个密文 m，但使用了两个不同的公钥指数。这两个指数需要满足 $gcd(e_1,e_2)=1$。

因为两个指数互素，那么就存在 a,b 使得：

$$
ae_1+be_2=1
$$

于是就有：

$$
c_1^ac_2^b=\left(m^{e_1}\right)^a\left(m^{e_2}\right)^b=m^{e_1a+e_2b}=m
$$

那么只需要求出对应的**贝祖系数**就可以还原出明文 m。

## 扩展欧几里得算法

一是可以直接手搓一个**扩展欧几里得算法**：

普通的欧几里得算法如下：

$$
(a,b)=\left(a,b \bmod a\right)
$$

扩展欧几里得算法：

```python
def euclid(a,b):
    if b==0:
        return (a,1,0)
    d,x1,y1=euclid(b,a%b)
    x=y1
    y=x1-(a//b)*y1
    return (d,x,y)

print(euclid(123,33))
```

还有就是有库有相关函数：`gmpy2.gcdext(a,b)`

返回一个元组 `(d,a,b)` 满足 `a*x+b*y=d`，如下：

```python
import gmpy2

print(gmpy2.gcdext(12312412312412412,1321241251524))
```

输出：

```
(mpz(12), mpz(-7835662329), mpz(73019144099690))
```

其中 `mpz` 是 `gmpy2` 自带的高精度整数类型，在大数运算时比 python 自带的 `int` 要快的多

可以使用 `int()` 强转

在运算时最好先转换为 `mpz` 类型，如下：

```python
a = gmpy2.mpz(你的大整数a)
b = gmpy2.mpz(你的大整数b)
g, s, t = gmpy2.gcdext(a, b)
```

## 26 班超杯决赛 | 图书馆的旧借阅卡

附件：

```
# 图书馆旧借阅卡 · RSA 公开参数
# c = m^e mod n，无填充
n = 82d943c4d890804e77c009facdcb350c1f21233cd9df8eb9369275ebf2cfcc6645c1a1c1b8359c14be4f0c3d1871a7f503def409f28b089a0a201bfe063845a7
e1 = 65537
c1 = 5b2dd3f014a8ff2d25db39fb8a8d056d92f814d5d307180b7da3973807f7aaf2f8d6904c889b69792d98c18cee67ed4d4293d275406b009cdd23d2e4d019d891
e2 = 17
c2 = 2ef1a8b4e7ed14fb57cc59dec97456355abe6315aeed401fb82a3521ed2a34a2480e53c694d32661edc4749583bf872cac3e2cd45525025d930205a24583865d
```

# Franklin-Reiter 相关消息攻击

当同一对密钥加密了两条有**线性关系**的明文，即使使用了很强的填充，攻击者也可以直接计算出明文

假设有两条密文满足：

$$
m_2=k\cdot m_1+b
$$

加密明文 $m_1$：

$$
m_1\equiv c_1^e\pmod n
$$

以及：

$$
m_2\equiv c_2^e\pmod n
$$

也就可以构造出两条多项式：

$$
\begin{gather}
f_1(x)=x^e-c_1\pmod n\\
f_2(x)=(ax+b)^e-c_2\pmod n
\end{gather}
$$

显然 $m_1$ 同时是这两个多项式的**根**。

在代数中，如果两个多项式有公共根，那么它们的最大公因式就包含 $(x-m_1)$ 这个因子

同时由于 `e=3`，多项式的次数很低，最多不会再有其他因式了。

而在 `sagemath` 中可以使用 `.gcd()` 函数求解多项式因式

有关 sagemath 的内容放到：

## 什么叫"多项式的最大公因式"？

举个例子：

$$
\begin{gather}
x^2-1=(x-1)(x+1)\\
(x-1)(x+2)
\end{gather}
$$

的最大公因式就是 $(x-1)$

如果一个多项式有一个根 `m`，那么它一定有一个因式是 $(x-m)$

# 广播攻击（带线性填充）

# dp 泄露攻击

dp 是什么？

在 RSA 解密中为了加速，通常会使用**中国剩余定理** [[系统5：数论#4.3 中国剩余定理]]

$$
m_p=c^{d_p}\pmod p
,m_q=c^{d_q}\pmod q
$$

其中：

$$
d_p=d\pmod {(p-1)},d_q=d\pmod {(q-1)}
$$

题目如果直接给出 `n,e,c,dp`，就是最经典的 dp 泄露场景

已知：

$$
ed\equiv 1\pmod{(p-1)(q-1)}
$$

可以写成：

$$
ed\equiv 1\pmod{(p-1)}
$$

同时有：

$$
d_p\equiv d\pmod{(p-1)}
$$

那么：

$$
\begin{gather}
ed_p\equiv 1\pmod{(p-1)}\\
ed_p=1+k(p-1)\\
ed_p-1=k(p-1)
\end{gather}
$$

这样就可以通过枚举 `k` 找到 `p`，也就是方法 1

**方法 1：枚举 k**

**方法 2：GCD**

用到了**费马小定理**：对于不被 p 整除的底数 a，有：

$$
a^{p-1}\equiv 1\pmod p
$$

可以发现 $e\cdot d_p-1$ 是 $p-1$ 的倍数，有：

$$
a^{ed_p-1}\equiv a^{k(p-1)}\equiv 1^{k}\equiv 1\pmod p
$$

$$
a^{ed_p-1}-1=kp
$$

也就是说，$a^{ed_p-1}-1$ 是 p 的倍数，直接取他和 n 的 GCD 即可

```python
from math import gcd
def attack_dp_gcd(n, e, dp):
    exponent = e * dp - 1
    for base in range(2, 1000):#这里就是a
        p = gcd(pow(base, exponent, n) - 1, n)
        if 1 < p < n:
            return p, n // p
    return None
```

# p,e,dp,c,b，其中 $n=p^bq$

**Takagi 方案下的 Hensel 提升（Hensel lifting）算法**

Takagi 方案是**多幂 RSA**，也就是 Muti-Prime RSA 的变体 => $n=p^d\cdot q$

$$
\begin{gather}
m'=c^{d_p-1}\pmod p\\
m_p=cm'\pmod p=c^{d_p}\pmod p\\
\end{gather}
$$

## **Hensel 提升**

在实数域上的**牛顿迭代法**：为了求出 $f(x)=0$ 的根，有迭代公式：

$$
x_{n+1}=x_n-\frac{f(x_n)}{f'(x_n)}
$$

在 **hensel 提升**中，假设要求解 $f(x)\equiv 0\pmod {p^k}$。
假设已经找到一个解 $x_k$ 满足 $f(x_k)\equiv0\pmod{p^k}$
也就是：

$$
f(x_k)\equiv 0\pmod {p^k}
$$

$$
f(x_k)=A\cdot p^k
$$

希望找到一个更准确的解 $x_{k+1}$，使得 $f(x_{k+1})\equiv0\pmod{p^{k+1}}$
设 $x_{k+1}=x_k+t\cdot p^k$，加上一个修正项，依据就是在不损失已有精度的前提下满足：

$$
x_{k+1}\equiv x_k\pmod {p^{k+1}}
$$

这样就能满足这个解能够同时满足高低精度，即不丢失低精度
代入得到：

$$
f(x_k+t\cdot p^k)
$$

使用**泰勒展开**：

$$
f(x_k+t\cdot p^k)=f(x_k)+f'(x_k)(t\cdot p^k)+\frac{f''(x_k)}{2!}(t\cdot p^k)^2+\cdots
$$

可以发现第三项在模 $p^{k+1}$ 下就已经消去了，也就是：

$$
f(x_k+t\cdot p^k)=f(x_k)+f'(x_k)(t\cdot p^k) \pmod {p^{k+1}}
$$

发现这和牛顿迭代法的形式是**类似的**！然后就是令这个式子等于 0，求解出修正量 `t`。
利用上述已有的低精度关系式：

$$
f(x_k)=A\cdot p^k
$$

得到：

$$
\begin{gather}
f(x_k)+f'(x_k)(t\cdot p^k)\equiv 0 \pmod {p^{k+1}}\\
A\cdot p^k+f'(x_k)(t\cdot p^k)\equiv 0 \pmod {p^{k+1}}\\
\end{gather}
$$

由于 p 是**质数**，可以在等式两边同时除去 p 的 k 次方

$$
\begin{gather}
A+f'(x_k)\cdot t\equiv 0 \pmod {p^{k+1}}\\
\end{gather}
$$

移动得到：

$$
\begin{gather}
f'(x_k)\cdot t\equiv -A \pmod {p^{k+1}}\\
t\equiv -A\cdot [f'(x_k)]^{-1} \pmod {p^{k+1}}\\
\end{gather}
$$

求解出 `t` 后即可算出从模 $p^k$ 到模 $p^{k+1}$ 的精度提升

回到 Takagi 方案的 Hensel 提升：
要求的是：

$$
\begin{gather}
m^e\equiv c\pmod n\\
m^e\equiv c\pmod {p^bq}
\end{gather}
$$

根据中国剩余定理，等价于方程组：

$$
\begin{cases}
m^e\equiv c\pmod {p^b}\\
m^e\equiv c\pmod {q}
\end{cases}
$$

**什么是同余方程解的精度**？假设想要解的是最高精度的方程 $f(x)\equiv 0\pmod{p^3}$，
如果可以找到 $f(x_1)\equiv 0\pmod{p}$，这样只能说明 $x_1$ 是 p 的倍数，而并非是 $p^3$ 的倍数。这就是低精度的解满足低精度的方程。

**什么是牛顿迭代法**？
利用函数的一阶导数，通过切线逼近来逐步逼近方程的根
设 $f:\mathbb R \rightarrow \mathbb R$ 可微，要求解 f(x)=0，假设 $x_k$ 是当前近似根，在 $x_k$ 处作 f 的切线：

$$
y=f(x_k)+f'(x_k)(x-x_k)
$$

令 y=0：

$$
x_{k+1}=x_k-\frac{f(x_k)}{f'(x_k)},k=0,1,2,\cdots
$$

**泰勒展开**

$f(x)$ 在 $x=a$ 处的泰勒展开公式：

$$
f(x)=f(a)+f'(a)(x-a)+\frac{f''(a)}{2!}(x-a)^2+\cdots
$$

# 参考

[RSA 介绍 - CTF Wiki](https://ctf-wiki.org/crypto/asymmetric/rsa/rsa_theory)
[RSA同余式证明 - DeepSeek](https://chat.deepseek.com/a/chat/s/a171d67f-9ce9-414c-9cb3-30962f6d8388)
《公钥密码学的数学基础》王小云 等著\
[最大公约数 - OI Wiki](https://oi-wiki.org/math/number-theory/gcd/)
[中国剩余定理 - OI Wiki](https://oi-wiki.org/math/number-theory/crt/)

# 结语

还没想好

# 一些补充

## PKCS#1

一种公钥密码学标准

## CRT 加速

思路：把一个大模数的模幂拆成两个小模数的模幂，分别算完再用 CRT 合并

其中模幂的代价大致**和模数的位长成正比**

1. 预计算

给定私钥 (n,d) 和因子 `p`，`q`

$$
\begin{gather}
dp=d \pmod {(p-1)}\\
dq=d \pmod {(q-1)}\\
qinv=q^{-1}\pmod p
\end{gather}
$$

其中 `dp`，`dq`，`qinv` 是 CRT 加速的参数，通常直接存放在私钥文件中（PKCS\#1 的私钥格式就包含这些字段）

2. 解密时（对每个密文 `c`）

$$
\begin{gather}
m_1=c^{dp}\pmod p\\
m_2=c^{dq}\pmod q\\
h=qinv\cdot (m_1 -m_2)\pmod p\\
m=m_2+h\cdot q
\end{gather}
$$

可以找到 $m_1$，$m_2$ 满足：

$$
\begin{gather}
m\equiv m_1\pmod p\\
m\equiv m_2\pmod q
\end{gather}
$$

由于 p，q 之间是互质的，CRT 保证这个 `m` 是唯一的

$$
dp=d\pmod {(p-1)}
$$

$$
dp=d+k(p-1)
$$

$$
d=dp-k(p-1)
$$

然后涉及到**费马小定理**：

$$
c^d=c^{dp-k(p-1)}=c^{dp}\cdot c^{k(p-1)}\equiv c^{dp}\pmod p
$$

也就是：

$$
m\equiv m_1\pmod p
$$

最后的公式就不推了
