// Один PSD на развёртку «Спрут-СДМ» (на будущие окраски):
//   ach_sprut.psd        — атлас своих деталей: группа «СХЕМА: …» (композиция слоёв), над ней общий слой того, что от
//                          окраски не зависит (кабели, рукав ленты, штыри антенны, рукояти, оправы, стёкла), и скрытая развёртка;
//   ach_sprut_turret.psd — краска башни RHS: оригинал и слой заплаток вместо теней снятых мортирок и ящика.
// buildAtlas / buildTurret вызываются из make_psd.ps1.
function setup() {
    app.preferences.rulerUnits = Units.PIXELS;
    app.displayDialogs = DialogModes.NO;
}

function newDoc(probeFile, name) {
    var probe = app.open(new File(probeFile));
    var size = probe.width.value;
    probe.close(SaveOptions.DONOTSAVECHANGES);
    return app.documents.add(size, size, 72, name, NewDocumentMode.RGB, DocumentFill.WHITE);
}

function place(doc, file, name, target) {
    var s = app.open(new File(file));
    if (s.mode != DocumentMode.RGB) s.changeMode(ChangeMode.RGB);
    if (s.activeLayer.isBackgroundLayer) s.activeLayer.isBackgroundLayer = false;
    s.activeLayer.name = name;
    s.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
    s.close(SaveOptions.DONOTSAVECHANGES);
    app.activeDocument = doc;
    var layer = doc.layers[0];
    if (target) layer.move(target, ElementPlacement.PLACEATEND);
    return layer;
}

function savePng(doc, file) {
    doc.saveAs(new File(file), new PNGSaveOptions(), true, Extension.LOWERCASE);
}

function savePsd(doc, file) {
    var opt = new PhotoshopSaveOptions();
    opt.layers = true;
    opt.layerComps = true;
    doc.saveAs(new File(file), opt, false);
    doc.close(SaveOptions.DONOTSAVECHANGES);
}

function buildAtlas(src, psdPath, checkDir) {
    setup();
    var doc = newDoc(src + '/shade.png', 'ach_sprut');
    var group = doc.layerSets.add();
    group.name = 'СХЕМА: стандарт RHS';
    // порядок снизу вверх: база, затенение, грязь, износ
    place(doc, src + '/base.png', 'База (краска донора, зерно, пятна)', group);
    var upper = [['shade.png', 'Затенение'], ['dirt.png', 'Пыль, грязь и ржавчина'], ['wear.png', 'Износ кромок и сколы']];
    for (var u = 0; u < upper.length; u++) {
        var layer = place(doc, src + '/' + upper[u][0], upper[u][1], null);
        if (u == 0) layer.blendMode = BlendMode.MULTIPLY;
        layer.move(group.layers[0], ElementPlacement.PLACEBEFORE);
    }
    var common = place(doc, src + '/common.png', 'Общее: кабели, рукав ленты, антенна, рукояти, оправы, стёкла', null);
    common.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    var uv = place(doc, src + '/uv.png', 'Развёртка (UV)', null);
    uv.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    uv.visible = false;
    doc.layerComps.add('СХЕМА: стандарт RHS', '', true, false, true);
    savePng(doc, checkDir + '/psd_atlas.png');
    savePsd(doc, psdPath);
    return 'ok';
}

function buildTurret(original, patch, psdPath, checkDir) {
    setup();
    var doc = newDoc(original, 'ach_sprut_turret');
    place(doc, original, 'RHS sprut_turret_co (оригинал)', null);
    var p = place(doc, patch, 'Заплатки вместо теней мортирок и ящика', null);
    p.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    savePng(doc, checkDir + '/psd_turret.png');
    savePsd(doc, psdPath);
    return 'ok';
}
