"""Portrait de l'auteur pour la quatrième : photo naturelle, seul le fond change."""
from pathlib import Path

ICC_CMJN = ("/usr/share/color/icc/colord/FOGRA39L_coated.icc", "/usr/share/color/icc/ghostscript/default_cmyk.icc")


def author_photo(src, bg, recipe):
    """Portrait de l'auteur, au naturel : vraies couleurs de peau, le visage tel qu'il
    est.  Seul le fond bleu d'origine est détouré et remplacé par un aplat de la palette
    (Forêt), et les reflets bleus du fond sur les cheveux et les contours sont retirés.  Pour
    l'impression, le sujet passe en CMJN par un profil FOGRA39 (240 % d'encre au plus,
    comme le reste de la couverture) et le fond prend sa recette CMJN exacte."""
    import numpy as np
    from PIL import Image, ImageCms, ImageFilter
    src_im = Image.open(src).convert("RGB")
    w, h = src_im.size                                    # cadrage sur le visage, cheveux compris
    c = round(min(w, h) * 0.8)
    src_im = src_im.crop(((w - c) // 2, 0, (w - c) // 2 + c, c))
    im = np.asarray(src_im).astype(float) / 255
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    blur = lambda a, rad: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(rad))) / 255
    q = (b - r) / (b + 0.05)                              # le fond : là où le bleu domine le rouge, coins sombres compris
    m = blur(np.clip((q - 0.3) / 0.2, 0, 1) * np.clip((b - r - 0.03) / 0.04, 0, 1), 1.2)   # (pas les noirs de la barbe)
    # reflets bleus du fond d'origine dans les mèches et sur les contours : près du fond
    # seulement (les iris et le visage n'y sont pas), un pixel plus bleu que rouge reprend
    # la teinte brune des cheveux s'il est sombre, un gris neutre s'il est clair, à
    # luminosité égale
    near = np.clip(blur(m > 0.5, 14) * 4, 0, 1)
    rows = np.arange(c)[:, None] / c                      # le haut des cheveux touche le bord de l'image,
    near = np.maximum(near, ((rows < 0.05) | (rows > 0.88)) * np.ones((1, c)))   # le t-shirt prend le bleu dans ses ombres
    Y = 0.299 * r + 0.587 * g + 0.114 * b
    near = np.maximum(near, (rows < 0.3) * (Y < 0.3))   # et toutes les mèches sombres, au-dessus des sourcils
    wc = np.clip((b - r + 0.03) / 0.06, 0, 1) * (1 - m) * near
    t = np.clip((Y - 0.35) / 0.3, 0, 1)[..., None]
    brown = np.array([1.24, 0.93, 0.73])                  # brun médian des cheveux, rapporté à sa luminosité
    target = Y[..., None] * ((1 - t) * brown + t)
    subject = np.stack([r, g, b], -1) * (1 - wc[..., None]) + target * wc[..., None]
    bg_rgb = np.array([int(bg[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    rgb = subject * (1 - m[..., None]) + bg_rgb * m[..., None]
    rgb8 = (np.clip(rgb, 0, 1) * 255 + 0.5).astype("uint8")
    sub8 = Image.fromarray((np.clip(subject, 0, 1) * 255 + 0.5).astype("uint8"))
    icc = next((p for p in ICC_CMJN if Path(p).exists()), None)
    if icc:
        cmyk = np.asarray(ImageCms.profileToProfile(sub8, ImageCms.createProfile("sRGB"), icc,
                                                    renderingIntent=ImageCms.Intent.PERCEPTUAL, outputMode="CMYK")) / 255
    else:                                                 # repli sans profil : conversion simple
        k = 1 - subject.max(-1)
        cmy = (1 - subject - k[..., None]) / np.maximum(1 - k[..., None], 1e-6)
        cmyk = np.concatenate([cmy, k[..., None]], -1)
    tot = cmyk.sum(-1)                                    # 240 % d'encre au plus : on retire du CMJ
    over = np.clip(tot - 2.4, 0, None)
    cmy_sum = np.maximum(cmyk[..., :3].sum(-1), 1e-6)
    cmyk[..., :3] *= (1 - over / cmy_sum)[..., None]
    cmyk = cmyk * (1 - m[..., None]) + np.array(recipe) * m[..., None]
    cmyk8 = (np.clip(cmyk, 0, 1) * 255 + 0.5).astype("uint8")
    return {"size": (rgb8.shape[1], rgb8.shape[0]), "rgb": rgb8.tobytes(), "cmyk": cmyk8.tobytes(), "icc": icc}
