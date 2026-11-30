# Runbook — pilotage quotidien de @terminus.nc

Ce fichier est lu chaque jour par la tâche programmée « Terminus Instagram, pilotage quotidien ».
Il décrit ce qu'elle doit faire, dans l'ordre. Les rapports sont écrits en français ; tout ce qui est publié est en anglais.

## Contexte

- Compte : Instagram @terminus.nc (compte Créateur), série animée TERMINUS, réalisée par NUKEBOX et produite par Narrative Coders.
- Publication : Buffer, organisation `6b07595b397d12f840a183ba`, canal Instagram `6b0aa0018541f09ecbd0f59f`, fuseau Europe/Paris.
- Médias : ce dépôt public, servis par `https://raw.githubusercontent.com/narrativecoder/nc-alice/main/<chemin>`.
- Calendrier : `ops/schedule.json` (une entrée par publication, avec `status` : todo, scheduled, sent, failed, skipped).
- Forfait Buffer gratuit : 10 publications programmées au maximum en même temps.

## Références à lire avant tout texte ou visuel
- Le scénario complet n'est pas dans ce dépôt public, pour ne rien divulgâcher. Repères : Jona a 10 ans ; la famille vit sur une petite île et prend le ferry pour le marché de Yonaguni, la grande île, où se trouve aussi la prison. Règles à respecter :
  - personnages et éléments utilisables librement : Jona, Jeff, Eve (sa voix et sa disparition), Masaki en prison et son monologue, le Triumvirat et sa salle de contrôle, l'équipe d'enquêteurs Blind Spot, l'île de Yonaguni, la traversée, le marché ;
  - jamais Masaki et Jona ensemble dans une vidéo, rien de ce qui se passe dans l'épisode après 9 min 44 s, et aucune explication de ce que fait la machine du Triumvirat ;
  - en cas de doute sur un visuel ou une phrase, ne pas le publier et le signaler dans le rapport.
- Charte visuelle validée par Goulwen le 28 novembre 2026 :
  - typographie **Barlow Condensed** (SemiBold pour les titres, en capitales très espacées, blanc bleuté avec un léger halo) ; sous-titres en **Barlow Medium**, en minuscules, ombre douce, sans bandeau ;
  - effets d'apparition des titres dans les Reels : **glitch** (décalage rouge et bleu, tranches, ligne de balayage) et **mots qui claquent** (chaque mot arrive avec flash et léger tremblement) ;
  - logo : le logo officiel détouré (`logo_v04.png`), grand, sur une **plaque sombre aux bords bleutés posée sur un verre dépoli léger** (peu opaque) ; le logo `cover_v01.png` en carton de fin.

## Deux registres, moitié-moitié (consigne de Goulwen, 29 novembre 2026)

Toutes les prochaines stories, tous les prochains Reels et posts vidéo alternent deux registres, à parts égales :

- **Type A** : montage très nerveux, calé à l'image sur la musique, regards verrouillés, passes négatif, seuil et violet, mots qui claquent. Référence de niveau : « virtuose ».
- **Type B** : à l'opposé, contemplatif. Deux ou trois plans longs, léger travelling, fondus, une seule phrase en petit, logo discret, musique calme.

Règles de cadrage, de fin et de son (consignes de Goulwen, 29 novembre 2026), valables pour **toutes** les publications :
- **Le sujet est toujours centré, et un visage n'est jamais coupé.** Si un visage est plus large que le cadre vertical, l'image est montrée en bande centrée sur un fond flou d'elle-même, jamais recadrée dans le visage. Aucun texte ne passe sur un visage.
- **Chaque pièce de type B se termine par une belle couverture** tirée du pack marketing (affiches verticales), avec le logo TERMINUS bien visible sur sa plaque. À défaut, la couverture TERMINUS (`cover_v01.png`).
- **Titre de fin sans bloc noir** (choix de Goulwen, 29 novembre 2026) : le logo TERMINUS est posé directement sur l'image, en blanc, avec une ombre douce derrière les lettres, jamais sur une plaque sombre. Sur les pièces de **type A**, il arrive par le **rayon violet** (le rayon descend, flash, le logo reste incandescent puis refroidit). Sur les pièces de **type B**, il arrive par une **mise au point** (grand et flou, puis net, avec un seul reflet qui traverse les lettres).
- **Le logo n'est jamais posé sur un personnage** : il va dans une zone libre de l'affiche (ciel, nuages, décor).
- **De la musique sur tous les contenus vidéo** (stories, Reels, teasers), sauf éventuellement quand il y a des dialogues : une scène dialoguée garde le son de l'épisode. Les stories fabriquées à l'étape 3 reçoivent un des extraits de `ops/music/` (14 s, tirés des musiques de la série), coupé à la durée de la story avec un fondu de sortie, en changeant d'extrait d'une story à l'autre. Une image fixe ou un carrousel ne peut pas porter de musique via Buffer : le noter dans le rapport.


Règles :
- Dans `schedule.json`, chaque entrée porte `register` : `A`, `B`, ou `null` pour les contenus du calendrier d'origine (scènes dialoguées, carrousels, affiches).
- Sur une même journée, alterner A et B ; sur 7 jours glissants, viser autant de A que de B parmi les stories et parmi les Reels.
- Les pièces A et B sont dans `ab/`. Elles sont fabriquées par lots depuis la conversation nc-alice, à partir de l'épisode et du dossier MUSIC, qui ne sont pas dans ce dépôt : **la tâche quotidienne ne peut pas en fabriquer**.
- Quand il reste moins de 2 jours de pièces A/B à programmer, le signaler en tête du rapport (« stock A/B bas ») et, en attendant le lot suivant, compléter avec les stories de l'étape 3.
- Ne jamais programmer deux fois la même pièce comme Reel. Une pièce peut passer une fois en story et une fois en Reel.

## Rythme et visuels (consignes de Goulwen, 30 novembre 2026)

- **Un Reel par jour**, à 18 h ; les jours où un post ou un carrousel est déjà à 18 h, le Reel passe à 12 h 30. Jamais deux Reels le même jour.
- **Une seule story par jour**, à 19 h, tant que le compte a moins de 100 abonnés (les stories ne touchent que les abonnés).
- **Jamais la même pièce en Reel et en story le même jour.**
- **Boucle des stories jusqu'au 31 décembre** : quand la série de stories est épuisée, on reposte en boucle les stories validées (liste ci-dessous) au lieu d'en fabriquer. Les entrées `story_loop_MMJJ` de `schedule.json` le font déjà jusqu'au 31/12 ; au-delà, prolonger la boucle dans le même ordre, sans repasser une pièce A/B en story (une pièce A/B ne passe qu'une fois en story).
  - Stories validées pour la boucle (musique incluse, logo jamais sur un visage) : `stories_v2/day_05/story_3_music.mp4`, `day_07/story_1_music.mp4`, `day_07/story_2_music.mp4`, `day_06/story_2_music.mp4`, `day_03/story_2_music.mp4`, `day_03/story_3_music.mp4`, `day_04/story_1_music.mp4`, `day_04/story_2_music.mp4`, `day_04/story_3_music.mp4`, `day_05/story_2_music.mp4`.
  - Écartées (logo ou texte sur un visage, ou Masaki et Jona ensemble) : les stories des jours 1 et 2, `day_03/story_1`, `day_05/story_1`, `day_06/story_1`, `day_06/story_3`, `day_07/story_3`.
- **Champ `hold`** : une entrée qui porte `hold` n'est jamais programmée ; elle attend la validation de Goulwen.
- **Lot de Reels v3** (`reels_v3/`, 20 Reels, 10 A et 10 B, du 8 au 31/12) : fabriqués le 30/11 avec `ops/make_reels_v3.py` à partir des seules images fixes du dépôt et des extraits de `ops/music/`, parce que l'épisode n'était pas accessible. Si l'épisode devient disponible, les Reels A de ce lot sont à refaire à partir des vraies images.
- **Logo option 3 « Faisceau »** (choix de Goulwen, 30/11) : sur les stories, le logo TERMINUS est posé en haut, dans une zone libre au-dessus de l'image, et arrive par un faisceau violet vertical (descente, flash, logo chauffé à blanc qui refroidit). Jamais de plaque, jamais sur un visage ni sur un personnage. Script : `ops/make_stories_v3.py` (sorties `stories_v3/`, musique incluse).
- **Glimpses** (consigne de Goulwen, 30/11) : des éclats fréquents de la scène de baston (prison) et de la fin juste avant la téléportation, en coupes modernes (zoom, flash, whip, RGB split, négatif violet), calés sur les temps de la musique « chase ». Pièces longues `ab/TERMINUS_A4_*` et `ab/TERMINUS_A5_*` ; éclats de 1,2 s `ab/bursts/GLIMPSE_FIGHT|VIOLET|MIX.mp4`, ajoutés en fin de certaines stories (v3 J5-3, J6-3, J7-2). Script : `ops/make_glimpse.py` (tourne sur la machine de Goulwen, il lit l'épisode).
  - Spoilers : plans seuls uniquement (yeux de Jona, visage de Masaki, Jeff qui court vers le vortex, faisceau du satellite, ciel violet). Jamais Masaki et Jona ensemble, jamais le dôme ni le cratère.
- Stories validées ajoutées à la boucle : toutes les `stories_v3/day_05..07/story_N.mp4` (elles remplacent leurs versions `stories_v2` dans la boucle).
- Le logo officiel détouré (blanc) est dans `ops/assets/logo_white.png`.

## Étapes

### 1. Synchroniser
- `list_posts` sur le canal Instagram : pour chaque entrée de `schedule.json` qui a un `buffer_id`, mettre à jour `status` (sent, failed, scheduled).
- Une publication `failed` : noter l'erreur dans le rapport, ne pas la reprogrammer en boucle (une seule nouvelle tentative, le lendemain, au même horaire).

### 2. Remplir la file
- Programmer, dans l'ordre chronologique, les entrées `todo` des 3 prochains jours, sans dépasser 10 publications programmées au total.
- Une entrée `todo` dont la date est passée : la décaler au prochain créneau libre du même type (story 17 h, 19 h ou 21 h ; post ou Reel 18 h) et le noter dans le rapport.
- Formats Buffer (`create_post`, `schedulingType: automatic`, `mode: customScheduled`, `dueAt` avec l'offset de Europe/Paris) :
  - story : un `video` (stories animées de 6 s, dans `stories_v2/`) ou un `image`, `metadata.instagram = {type: story, shouldShareToFeed: false, isAiGenerated: true}`, **aucun texte** (un texte ou un sticker fait basculer en simple rappel).
  - reel : un `video`, `{type: reel, shouldShareToFeed: true, isAiGenerated: true}`, légende dans `text`.
  - post et carousel : une ou plusieurs `image`, `{type: post, shouldShareToFeed: true, isAiGenerated: true}`, légende dans `text`.
  - Chaque image a un `altText` en anglais qui décrit l'image.
- Écrire le `buffer_id` et `status: scheduled` dans `schedule.json`.

### 3. Fabriquer les stories quand le stock s'épuise
- **Remplacé jusqu'au 31/12/2026 par la boucle des stories validées** (voir « Rythme et visuels »). Ce qui suit ne s'applique qu'après le 31/12, si Goulwen ne donne pas d'autre consigne.
- Les stories des jours 1 à 7 sont prêtes (`stories_v2/`, vidéos de 6 s). À partir du jour 8, s'il reste moins de 2 jours de stories programmables, en fabriquer 3 par jour à partir des images du dépôt (`posts/`, `stories/`), au format 1080 × 1920 : image plein cadre assombrie en bas, logo TERMINUS sur sa plaque en haut, une phrase courte en capitales Barlow Condensed (polices dans `ops/fonts/`), texte entre y = 1300 et y = 1600. Le script `ops/make_stories_v2.py` et sa bibliothèque `ops/tfx.py` produisent exactement ce style.
- Les phrases : en anglais, courtes, sans tiret long, sans spoiler (ni sphère, ni cratère, ni planète, ni fin de l'épisode), en lien avec la publication du jour.
- Les enregistrer dans `stories/day_NN/`, les ajouter à `schedule.json`, committer et pousser avant de les programmer.

### 4. Mesurer
- `get_aggregated_post_metrics` sur le canal Instagram : la veille et les 7 derniers jours.
- Relever ce qui a le mieux marché (portée, interactions) et ce qui a décroché.

### 5. Préparer l'engagement du jour (à faire par Goulwen, jamais automatiquement)
- Ne jamais s'abonner, aimer, commenter ou envoyer de message à la place du compte : c'est contraire aux règles d'Instagram et un compte neuf se fait restreindre.
- Proposer 10 comptes à suivre (créateurs d'animation indépendante, films et séries faits avec l'IA, fans d'anime et de science-fiction, de taille comparable ou un peu au-dessus), trouvés par recherche web, avec le lien et une ligne sur pourquoi.
- Rédiger 5 à 8 commentaires prêts à coller, pour des posts récents de ces comptes ou de comptes du même univers : en anglais, 1 à 3 phrases, une seule idée, précis sur le post, respectueux, jamais d'insulte, jamais de « great post », jamais de mention de Terminus ni de lien. Pas de tiret long ni de formule toute faite.
- Ne pas recommenter les mêmes comptes deux jours de suite.

### 6. Rendre compte
- Écrire `reports/AAAA-MM-JJ.md` en français :
  1. Ce qui a été publié depuis le dernier rapport, et ce qui a échoué.
  2. Ce qui est programmé pour les 3 prochains jours.
  3. Les chiffres (abonnés si visibles, portée, interactions) et leur évolution.
  4. La liste d'engagement du jour (comptes à suivre, commentaires à coller).
  5. Trois axes d'amélioration concrets, et une proposition pour rendre la page plus convaincante (accroches, rythme, formats, collaborations).
- Committer `ops/schedule.json`, les nouvelles stories et le rapport, puis pousser.
- Terminer par un résumé de 5 lignes du rapport.

## Interdits
- Supprimer ou modifier une publication déjà en ligne, changer les réglages du compte, répondre à des messages privés.
- Publier un contenu qui n'est pas dans `schedule.json` ou fabriqué selon l'étape 3.
- Toute action payante (forfait Buffer, publicité).
