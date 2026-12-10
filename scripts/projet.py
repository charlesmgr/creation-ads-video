"""L'état d'une ad : étapes, validations, budget, décisions, journal de la review. Tout tient dans projet.json, pour reprendre dans n'importe quelle session.

  projet.py init <dossier> --nom "…" --format drama --duree 90 [--budget 40] [--long-drama]
  projet.py etat
  projet.py valider <étape> "<les mots de l'utilisateur>" [--saute "raison"]     --saute : il a passé une étape d'avant (demande, ou travail fourni)
  projet.py refuser <étape> "<ce qu'il a relevé>" [--vu]     --vu : la review l'avait déjà signalé
  projet.py review <étape> "<verdict de ma review, défauts corrigés>"
  projet.py decision "<décision>"
  projet.py images gpt|antigravity     le moteur des images de cette ad, choisi par l'utilisateur
  projet.py budget <montant> "<accord de l'utilisateur>" [--animatique <plafond>]
  projet.py regler <n° de dépense> <montant réel> ["note"]
Étapes : fiche, textes, decoupage, references, images, animatique, lot-30s, lot-1min, video, hook"""
import argparse, json, time
from pathlib import Path
import commun as c

ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
s = ap.add_subparsers(dest='cmd', required=True)
x = s.add_parser('init'); x.add_argument('dossier'); x.add_argument('--nom', required=True); x.add_argument('--format', required=True)
x.add_argument('--duree', type=int, required=True); x.add_argument('--budget', type=float); x.add_argument('--long-drama', action='store_true')
s.add_parser('etat')
for nom in ('valider', 'refuser', 'review'):
    x = s.add_parser(nom); x.add_argument('etape', choices=c.ETAPES); x.add_argument('texte')
    if nom == 'valider': x.add_argument('--saute')
    if nom == 'refuser': x.add_argument('--vu', action='store_true')
x = s.add_parser('decision'); x.add_argument('texte')
x = s.add_parser('images'); x.add_argument('moteur', choices=['gpt', 'antigravity'])
x = s.add_parser('budget'); x.add_argument('montant', type=float); x.add_argument('accord'); x.add_argument('--animatique', type=float)
x = s.add_parser('regler'); x.add_argument('n', type=int); x.add_argument('montant', type=float); x.add_argument('note', nargs='?', default='')
a = ap.parse_args()
quand = time.strftime('%Y-%m-%d %H:%M')

if a.cmd == 'init':
    d = Path(a.dossier)
    if (d / 'projet.json').exists():
        c.stop(f'{d}/projet.json existe déjà')
    for n in ('fourni', 'textes', 'decoupage', 'references', 'images', 'audio', 'animatique', 'video', 'validations', 'livraison'):
        (d / n).mkdir(parents=True, exist_ok=True)
    budget = a.budget or (250.0 if a.long_drama else 40.0)
    drama = a.long_drama or a.format.lower().startswith('drama')  # un drama : 10 $ jusqu'à l'animatique, 3 $ sinon
    p = {'nom': a.nom, 'format': a.format, 'duree_s': a.duree, 'cree': quand, 'budget': budget, 'plafond_animatique': 10.0 if drama else 3.0,
         'etapes': {e: {'statut': 'à faire'} for e in c.ETAPES}, 'decisions': [], 'journal': [], 'depenses': []}
    (d / 'projet.json').write_text(json.dumps(p, ensure_ascii=False, indent=1), encoding='utf-8')
    print(f"{d} prêt : budget {budget:.0f} $, dont {p['plafond_animatique']:.0f} $ au plus jusqu'à l'animatique")
elif a.cmd == 'etat':
    p = c.lire_projet()
    print(f"{p['nom']} · {p['format']} · {p['duree_s']} s")
    for e in c.ETAPES:
        if e not in p['etapes']: continue      # une étape ajoutée au skill après la création de cette ad
        v = p['etapes'][e]; print(f"  {e:11s} {v['statut']:9s} {v.get('mots', '')[:90]}")
    print(f"Budget : {c.depense(p):.2f} / {p['budget']:.2f} $ (préproduction {c.depense(p, 'preproduction'):.2f} / {p['plafond_animatique']:.2f} $)")
    print('Images : ' + {'gpt': 'GPT (Codex CLI)', 'antigravity': 'Antigravity CLI'}.get(p.get('images'), "moteur pas encore choisi : le demander à l'utilisateur"))
    for d in p['decisions'][-12:]:
        print(f"  décision {d['quand']} : {d['texte']}")
    for e in c.ETAPES:
        j = [k for k in p['journal'] if k['etape'] == e]
        if j:
            rates = sum(1 for k in j if k['type'] == 'refus' and not k['vu_par_la_review'])
            print(f"  review {e} : {sum(1 for k in j if k['type'] == 'validation')} validation(s), {sum(1 for k in j if k['type'] == 'refus')} refus dont {rates} que la review n'avait pas vus")
else:
    with c.ouvrir_projet() as p:
        if a.cmd == 'valider':
            i = c.ETAPES.index(a.etape); avant = [e for e in c.ETAPES[:min(i, c.ETAPES.index('animatique') + 1)] if e in p['etapes'] and not c.validee(p, e)]
            if avant and not a.saute: c.stop(f"étapes d'avant non validées : {', '.join(avant)}. --saute \"raison\" si l'utilisateur a demandé de les passer.")
            if avant: p['decisions'].append({'quand': quand, 'texte': f"{', '.join(avant)} sautée(s) avant {a.etape} : {a.saute}"})
            p['etapes'][a.etape] = {'statut': 'validée', 'mots': a.texte, 'quand': quand}
            p['journal'].append({'quand': quand, 'etape': a.etape, 'type': 'validation', 'texte': a.texte})
        elif a.cmd == 'refuser':
            p['etapes'][a.etape] = {'statut': 'à refaire', 'mots': a.texte, 'quand': quand}
            p['journal'].append({'quand': quand, 'etape': a.etape, 'type': 'refus', 'texte': a.texte, 'vu_par_la_review': a.vu})
        elif a.cmd == 'review':
            p['journal'].append({'quand': quand, 'etape': a.etape, 'type': 'review', 'texte': a.texte})
        elif a.cmd == 'images':
            if p.get('images') != a.moteur: p['decisions'].append({'quand': quand, 'texte': f"images par {a.moteur} (avant : {p.get('images') or 'pas choisi'})"})
            p['images'] = a.moteur
        elif a.cmd == 'decision':
            p['decisions'].append({'quand': quand, 'texte': a.texte})
        elif a.cmd == 'budget':
            p['decisions'].append({'quand': quand, 'texte': f"budget {p['budget']:.2f} → {a.montant:.2f} $ : {a.accord}"}); p['budget'] = a.montant
            if a.animatique is not None: p['plafond_animatique'] = a.animatique
        elif a.cmd == 'regler':
            if not any(d['n'] == a.n for d in p['depenses']): c.stop(f'aucune dépense n° {a.n}')
            for d in p['depenses']:
                if d['n'] == a.n: d['montant'] = a.montant; d['note'] = a.note
    print('noté')
