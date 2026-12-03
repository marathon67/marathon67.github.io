---
titre: Traduire Sugarcube
date: 2017-03-19
categories: Twine
resume: Ce format d'histoire a une interface utilisateur assez conséquente : affichons-la en français.
---

## Une interface étudiée pour la traduction
L'interface de **Sugarcube2** est facile à traduire, car programmée spécifiquement pour cela. Toutes les chaînes de caractères qui en forment le texte sont codées sous forme de variables *Javascript*. Si vous lisez l'anglais, je vous invite à voir ce qu'en dit la [documentation officielle](http://www.motoslave.net/sugarcube/2/docs/localization.html).

Dans le code de **Sugarcube2** ces variables correspondent au fichier [strings.js](https://bitbucket.org/tmedwards/sugarcube/src/v2-release/src/l10n/strings.js). Je vous en propose une traduction en français que vous trouverez dans le fichier ci-dessous. Libre à vous, bien entendu, de la modifier ou de l'amender.
Rien de plus simple ensuite que de mettre cette traduction en place dans votre histoire.

## Ma traduction

```javascript
/*! Traduction de Sugarcube */
l10nStrings.identity = 'aventure';
l10nStrings.aborting = 'Echec';
l10nStrings.cancel   = 'Annuler';
l10nStrings.close    = 'Fermer';
l10nStrings.ok       = 'OK';
l10nStrings.errorTitle   ='Erreur';
l10nStrings.errorNonexistentPassage = 'le passage "{passage}" n\'existe pas.';
l10nStrings.errorSaveMissingData    = 'des éléments manquent dans la sauvegarde. Soit ce fichier n\'est pas une sauvegarde; soit il est corrumpu';
l10nStrings.errorSaveIdMismatch     = 'la sauvegarde provient d\'une fausse {identity}';
l10nStrings._warningIntroLacking  = 'Votre navigateur est incapable ou n\'autorise pas de ';
l10nStrings._warningOutroDegraded = '; ainsi {identity} fonctionne en mode dégradé. Vous pourrez peut-être continuer; mais certaines séquences risquent de ne pas fonctionner.';
l10nStrings.warningNoWebStorage   = '{_warningIntroLacking} l\'API de stockage de données{_warningOutroDegraded}';
l10nStrings.warningDegraded       = '{_warningIntroLacking} certaines des fonctionnalités requises par {identity}{_warningOutroDegraded}';
l10nStrings.debugViewTitle  = 'Mode débogage';
l10nStrings.debugViewToggle = 'Basculer le mode débogage';
l10nStrings.uiBarToggle   = 'Affiche/cache la barre d\'interface';
l10nStrings.uiBarBackward = 'Aller en arrière dans l\'aventure {identity}';
l10nStrings.uiBarForward  = 'Aller en avant dans l\'aventure {identity}';
l10nStrings.uiBarJumpto   = 'Aller à un point précis de l\'aventure {identity}';
l10nStrings.jumptoTitle = 'Sauter à';
l10nStrings.jumptoTurn  = 'Tourner';
l10nStrings.jumptoUnavailable = 'Aucun point de saut disponible maintenant\u2026';
l10nStrings.savesTitle       = 'Sauvegardes';
l10nStrings.savesDisallowed  = 'Les sauvegardes sont désactivées pour ce passage.';
l10nStrings.savesEmptySlot   = '— emplacement vide —';
l10nStrings.savesIncapable   = '{_warningIntroLacking} n\'a pas la capacité requise : les sauvegardes sont désactivées pour cette session.';
l10nStrings.savesLabelAuto   = 'Sauvegarde Auto';
l10nStrings.savesLabelDelete = 'Effacer';
l10nStrings.savesLabelExport = 'Enregistrer sur le disque\u2026';
l10nStrings.savesLabelImport = 'Charger depuis le disque\u2026';
l10nStrings.savesLabelLoad   = 'Charger';
l10nStrings.savesLabelClear  = 'Effacer tout';
l10nStrings.savesLabelSave   = 'Enregistrer';
l10nStrings.savesLabelSlot   = 'Emplacement';
l10nStrings.savesSavedOn     = 'Enregistré sur';
l10nStrings.savesUnavailable = 'Aucun emplacement de sauvegarde trouvé\u2026';
l10nStrings.savesUnknownDate = 'inconnu';
l10nStrings.settingsTitle = 'Préférences';
l10nStrings.settingsOff   = 'Off';
l10nStrings.settingsOn    = 'On';
l10nStrings.settingsReset = 'Réinitialiser';
l10nStrings.restartTitle  = 'Recommencer';
l10nStrings.restartPrompt = 'Êtes vous sûr(e) de vouloir recommencer ? Cette partie sera perdue.';
l10nStrings.shareTitle = 'Partager';
l10nStrings.autoloadTitle  = 'Chargement Auto';
l10nStrings.autoloadCancel = 'Aller au début';
l10nStrings.autoloadOk     = 'Chargement d\'une sauvegarde automatique';
l10nStrings.autoloadPrompt = 'Une sauvegarde automatique est disponible. La charger ou recommencer ?';
l10nStrings.macroBackText   = 'En arrière';
l10nStrings.macroReturnText = 'Retour'
```

## Installer la traduction

* Affichez le code en format brut. Comme pour tous les *Gists*, le plus pratique est de cliquer, en bas à droite de la fenêtre de code, sur `view raw`. Le code s'affiche dans un nouvel onglet, sans aucune mise en forme.

* Sélectionnez par `CTRL-a` et copiez par `CTRL-c`.

* Dans **Twine**, affichez l'histoire que vous voulez doter d'un format **Sugarcube2** en français.

![La fenêtre Javascript de Twine](/assets/images/twine-javascript_2.jpg)


* Ouvrez la fenêtre Javascript comme montré dans l'illustration précédente.
* Collez la traduction française de l'interface : le raccourci clavier est ici obligatoire : `CTRL-v`. Attention à ne pas écraser des lignes de code existantes, si vous en avez déjà insérées.

## Et voilà !

La copie d'écran ci-dessous vous montre le résultat obtenu dans mon démonstrateur [Mini-monde](https://www.bac-a-sable.eu/mini-monde/) en effectuant les opérations précédentes.

![L'interface en français](/assets/images/twine-javascript_1.jpg)
