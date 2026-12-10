// Один PSD на атлас LAV-AD: группа «СХЕМА: …» на каждую окраску (композиции слоёв), поверх них общий слой того, что от
// окраски не зависит (салон, отделение, металл, оружие, стёкла, экраны), и скрытый слой развёртки.
// buildPsd(папка PNG, путь PSD, папка проверочных PNG) — вызывается из make_psd.ps1.
function buildPsd(src, psdPath, checkDir) {
    var oldUnits = app.preferences.rulerUnits, oldDialogs = app.displayDialogs;
    app.preferences.rulerUnits = Units.PIXELS;
    app.displayDialogs = DialogModes.NO;
    var probe = app.open(new File(src + '/shade.png'));
    var size = probe.width.value;
    probe.close(SaveOptions.DONOTSAVECHANGES);
    var doc = app.documents.add(size, size, 72, 'ach_lav_ad', NewDocumentMode.RGB, DocumentFill.WHITE);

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

    // порядок в панели сверху вниз: DES, WDL, MDC, OLI
    var schemes = [['oli', 'СХЕМА: OLI (олива)'], ['mdc', 'СХЕМА: MDC (HIDF)'], ['wdl', 'СХЕМА: WDL (лес)'], ['des', 'СХЕМА: DES (пустыня)']];
    var groups = [];
    for (var i = 0; i < schemes.length; i++) {
        var g = doc.layerSets.add();
        g.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
        g.name = schemes[i][1];
        // порядок снизу вверх: база, затенение, грязь, потёртости, трафареты
        place('base_' + schemes[i][0] + '.png', 'База (краска и пятна)', g);
        var upper = [['shade.png', 'Затенение'], ['dirt_' + schemes[i][0] + '.png', 'Грязь и пыль'],
                     ['wear_' + schemes[i][0] + '.png', 'Потёртости'], ['stencil.png', 'Трафареты']];
        for (var u = 0; u < upper.length; u++) {
            var layer = place(upper[u][0], upper[u][1], null);
            if (u == 0) layer.blendMode = BlendMode.MULTIPLY;
            layer.move(g.layers[0], ElementPlacement.PLACEBEFORE);
        }
        groups.push(g);
    }
    var common = place('common.png', 'Общее: салон, отделение, оружие, металл, стёкла, экраны', null);
    common.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    var uv = place('uv.png', 'Развёртка (UV)', null);
    uv.move(doc.layers[0], ElementPlacement.PLACEBEFORE);

    for (var k = schemes.length - 1; k >= 0; k--) {
        for (var j = 0; j < groups.length; j++) groups[j].visible = (j == k);
        common.visible = true;
        uv.visible = false;
        doc.layerComps.add(schemes[k][1], '', true, false, true);
        var copy = new File(checkDir + '/psd_' + schemes[k][0] + '.png');
        doc.saveAs(copy, new PNGSaveOptions(), true, Extension.LOWERCASE);
    }
    // по умолчанию в файле открыт лес
    for (var m = 0; m < groups.length; m++) groups[m].visible = (schemes[m][0] == 'wdl');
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
