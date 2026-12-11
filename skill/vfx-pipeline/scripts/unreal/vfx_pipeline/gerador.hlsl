struct FR
{
    float h(float2 p) { p = frac(p * float2(0.1031, 0.1030)); p += dot(p, p.yx + 33.33); return frac((p.x + p.y) * p.x); }
    float vn(float2 uv, float per)
    {
        float2 p = uv * per; float2 i = floor(p); float2 f = frac(p); f = f * f * (3 - 2 * f);
        float2 a = fmod(i + per, per); float2 b = fmod(i + 1 + per, per);
        return lerp(lerp(h(a), h(float2(b.x, a.y)), f.x), lerp(h(float2(a.x, b.y)), h(b), f.x), f.y);
    }
    float fbm(float2 uv, float per)
    {
        return vn(uv, per) * 0.5333 + vn(uv + 0.37, per * 2) * 0.2667 + vn(uv + 0.71, per * 4) * 0.1333 + vn(uv + 0.13, per * 8) * 0.0667;
    }
};
FR n;
int m = (int)round(Mode);
float2 uv = UV;
float2 c = uv * 2 - 1;
float r = length(c);
float a = atan2(c.y, c.x) / 6.2831853 + 0.5;

if (m == 0)   // DETALHE: veios incandescentes tileaveis
{
    float2 w = uv + 0.30 * float2(n.fbm(uv + 0.2, 3), n.fbm(uv + 0.6, 3));
    float crista = pow(saturate(1 - abs(n.fbm(w, 4) * 2 - 1)), 9);
    float fina = pow(saturate(1 - abs(n.fbm(w + 0.5, 7) * 2 - 1)), 14);
    float massa = saturate((n.fbm(uv + 0.8, 3) - 0.35) * 2.2);
    float v = saturate(crista * 0.70 + fina * 0.45 + massa * 0.30);
    // base escura: no Detail a cor desta textura substitui a da particula
    float3 cor = lerp(float3(0.50, 0.10, 0.01), float3(1.0, 0.52, 0.06), saturate(v * 2));
    return lerp(cor, float3(1.0, 0.98, 0.88), saturate(v * 2 - 1));
}
if (m == 1)   // WARP: vetores em R e G, 0.5 = parado
{
    float x = (n.fbm(uv, 4) - 0.5) * 2.4;
    float y = (n.fbm(uv + float2(0.43, 0.17), 4) - 0.5) * 2.4;
    return float3(saturate(0.5 + x * 0.5), saturate(0.5 + y * 0.5), 1);
}
if (m == 2)   // CLARAO: estrela irregular (alpha)
{
    float q = r * 0.75;   // aproxima as pontas da borda do quadro
    float curtos = pow(saturate(n.vn(float2(a, 0.25), 31)), 3) * 0.40;
    // 12 raios repartidos por igual, com comprimento irregular
    float fase = a * 6 + n.vn(float2(a, 0.5), 6) * 0.6;
    float raio = pow(abs(cos(fase * 3.14159265)), 6);
    float alcance = 0.34 + raio * (0.15 + 0.50 * n.vn(float2(a, 0.75), 12)) + curtos * 0.5;
    float corpo = pow(saturate(1 - q / alcance), 1.3);
    float nucleo = pow(saturate(1 - q / 0.30), 2.0) * 1.25;
    float g = 0.72 + 0.56 * n.fbm(uv, 6);
    float v = saturate(max(corpo * g * 1.25, nucleo)) * saturate((0.98 - r) * 8);
    return v.xxx;
}
if (m == 3)   // ANEL de choque quebrado (alpha)
{
    float q = n.fbm(float2(a, r * 0.35), 9);
    float centro = 0.70 + (q - 0.5) * 0.22;
    float d = r - centro;
    float perfil = d > 0 ? saturate(1 - d / 0.07) : saturate(1 + d / 0.24);
    float v = pow(perfil, 1.4) * saturate(0.25 + 1.5 * n.fbm(float2(a, r * 0.8), 7)) * saturate((0.98 - r) * 8);
    float s = smoothstep(0.34, 0.64, n.fbm(float2(a, 0.3), 7));   // falhas no anel
    v *= 0.06 + 0.94 * s;
    return saturate(v).xxx;
}
// m == 4  BRASA: nuvem granulada para dissolver (alpha)
float f = n.fbm(uv, 5);
float borda = saturate(1 - r / (0.62 + (f - 0.5) * 0.7));
float grao = n.fbm(uv + 0.31, 9);
float v4 = pow(borda, 0.45) * saturate(0.90 + (grao - 0.5) * 2.6 + (f - 0.5) * 1.4) * saturate((0.96 - r) * 6);
return v4.xxx;
