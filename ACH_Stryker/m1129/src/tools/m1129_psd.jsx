// Один PSD на атлас своих узлов M1129: группа «СХЕМА: …» на каждую окраску (композиции слоёв), поверх них общий слой
// того, что от окраски не зависит (серые стойки, металл, резина, мины, стёкла и экран), и скрытый слой развёртки.
// buildPsd(папка PNG, путь PSD, папка проверочных PNG) — вызывается из make_psd.ps1.
function buildPsd(src, psdPath, checkDir) {
    var oldUnits = app.preferences.rulerUnits, oldDialogs = app.displayDialogs;
    app.preferences.rulerUnits = Units.PIXELS;
    app.displayDialogs = DialogModes.NO;
    var probe = app.open(new File(src + '/shade.png'));
    var size = probe.width.value;
    probe.close(SaveOptions.DONOTSAVECHANGES);
    var doc = app.documents.add(size, size, 72, 'ach_m1129', NewDocumentMode.RGB, DocumentFill.WHITE);

    function place(file, name, target) {
        var s = app.open(new File(src + '/' + file));
        if (s.mode != DocumentMode.RGB) s.changeMode(ChangeMode.RGB);
        if (s.activeLayer.isBackgroundLayer) s.activeLayer.isBackgroundLayer = false;
        s.activeLayer.name = name;
        var layer = s.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
        s.close(SaveOptions.DONOTSAVECHANGES);
        app.activeDocument = doc;
        layer = doc.layers[0];
        if (target) layer.move(target, ElementPlacement.PLACEATEND);
        return layer;
    }

    var schemes = [['od', 'СХЕМА: OD (грязный оливковый)'], ['d', 'СХЕМА: D (песочный)'], ['wd', 'СХЕМА: WD (зелёный)']];
    var groups = [];
    for (var i = 0; i < schemes.length; i++) {
        var g = doc.layerSets.add();
        g.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
        g.name = schemes[i][1];
        // порядок снизу вверх: база, затенение, грязь, потёртости
        place('base_' + schemes[i][0] + '.png', 'База (краска)', g);
        var shade = place('shade.png', 'Затенение', null);
        shade.blendMode = BlendMode.MULTIPLY;
        shade.move(g.layers[0], ElementPlacement.PLACEBEFORE);
        var dirt = place('dirt_' + schemes[i][0] + '.png', 'Грязь и пыль', null);
        dirt.move(g.layers[0], ElementPlacement.PLACEBEFORE);
        var wear = place('wear_' + schemes[i][0] + '.png', 'Потёртости', null);
        wear.move(g.layers[0], ElementPlacement.PLACEBEFORE);
        groups.push(g);
    }
    var common = place('common.png', 'Общее: стойки, металл, резина, мины, стёкла', null);
    common.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    var uv = place('uv.png', 'Развёртка (UV)', null);
    uv.move(doc.layers[0], ElementPlacement.PLACEBEFORE);

    for (var k = 0; k < schemes.length; k++) {
        for (var j = 0; j < groups.length; j++) groups[j].visible = (j == k);
        common.visible = true;
        uv.visible = false;
        doc.layerComps.add(schemes[k][1], '', true, false, true);
        var copy = new File(checkDir + '/psd_' + schemes[k][0] + '.png');
        doc.saveAs(copy, new PNGSaveOptions(), true, Extension.LOWERCASE);
    }
    // по умолчанию в файле открыт зелёный
    for (var m = 0; m < groups.length; m++) groups[m].visible = (m == groups.length - 1);
    uv.visible = false;
    var opt = new PhotoshopSaveOptions();
    opt.layers = true;
    opt.layerComps = true;
    doc.saveAs(new File(psdPath), opt, false);
    doc.close(SaveOptions.DONOTSAVECHANGES);
    app.preferences.rulerUnits = oldUnits;
    app.displayDialogs = oldDialogs;
    return 'ok ' + size;
}
