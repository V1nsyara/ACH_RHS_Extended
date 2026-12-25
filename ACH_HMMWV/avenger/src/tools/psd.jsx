// Один PSD на атлас Avenger: группы «СХЕМА: WDL (лес)» и «СХЕМА: DES (пустыня)», поверх них общий слой того, что от
// окраски не зависит (металл, оружие, ракеты, стёкла), и скрытый слой развёртки. На каждую окраску — композиция слоёв.
// buildPsd(папка PNG из textures.py, путь PSD, папка проверочных PNG, настройки) — вызывается из make_psd.ps1.
// Настройки нужны другим машинам (Hawkeye): name — имя документа, prefix — начало имён слоёв-файлов (второй атлас),
// common и uv — подписи слоёв. Слой тёмных брызг кладётся, только если есть speck_des.png.
function buildPsd(src, psdPath, checkDir, opt) {
    opt = opt || {};
    var pre = src + '/' + (opt.prefix || '');
    var oldUnits = app.preferences.rulerUnits, oldDialogs = app.displayDialogs;
    app.preferences.rulerUnits = Units.PIXELS;
    app.displayDialogs = DialogModes.NO;
    var probe = app.open(new File(pre + 'shade.png'));
    var size = probe.width.value, height = probe.height.value;
    probe.close(SaveOptions.DONOTSAVECHANGES);
    var doc = app.documents.add(size, height, 72, opt.name || 'ach_hmmwv_av', NewDocumentMode.RGB, DocumentFill.WHITE);

    function place(file, name) {
        var s = app.open(new File(pre + file));
        if (s.mode != DocumentMode.RGB) s.changeMode(ChangeMode.RGB);
        if (s.activeLayer.isBackgroundLayer) s.activeLayer.isBackgroundLayer = false;
        s.activeLayer.name = name;
        s.activeLayer.duplicate(doc, ElementPlacement.PLACEATBEGINNING);
        s.close(SaveOptions.DONOTSAVECHANGES);
        app.activeDocument = doc;
        return doc.layers[0];
    }

    // порядок в панели сверху вниз: DES, WDL
    var schemes = [['wdl', 'СХЕМА: WDL (лес)'], ['des', 'СХЕМА: DES (пустыня)']];
    var groups = [];
    for (var i = 0; i < schemes.length; i++) {
        var key = schemes[i][0];
        var g = doc.layerSets.add();
        g.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
        g.name = schemes[i][1];
        // снизу вверх, как складывает textures.py: краска, затенение, грязь, брызги, потёртости, трафареты
        var list = [['base_' + key + '.png', 'База (краска и пятна)'], ['shade.png', 'Затенение'],
                    ['dirt_' + key + '.png', 'Грязь и пыль']];
        if (key == 'des' && new File(pre + 'speck_des.png').exists) list.push(['speck_des.png', 'Тёмные брызги']);
        list.push(['wear_' + key + '.png', 'Потёртости'], ['stencil.png', 'Трафареты']);
        var base = place(list[0][0], list[0][1]);
        base.move(g, ElementPlacement.PLACEATEND);
        for (var u = 1; u < list.length; u++) {
            var layer = place(list[u][0], list[u][1]);
            if (list[u][0] == 'shade.png') layer.blendMode = BlendMode.MULTIPLY;
            layer.move(g.layers[0], ElementPlacement.PLACEBEFORE);
        }
        groups.push(g);
    }
    var common = place('common.png', opt.common || 'Общее: оружие, металл, ракеты, стёкла, каналы');
    common.move(doc.layers[0], ElementPlacement.PLACEBEFORE);
    var uv = place('uv.png', opt.uv || 'Развёртка (UV): розовое — башня, голубое — корпус');
    uv.move(doc.layers[0], ElementPlacement.PLACEBEFORE);

    for (var k = schemes.length - 1; k >= 0; k--) {
        for (var j = 0; j < groups.length; j++) groups[j].visible = (j == k);
        common.visible = true;
        uv.visible = false;
        doc.layerComps.add(schemes[k][1], '', true, false, true);
        var copy = new File(checkDir + '/' + (opt.prefix || '') + 'psd_' + schemes[k][0] + '.png');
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
    return 'ok ' + size + 'x' + height;
}
