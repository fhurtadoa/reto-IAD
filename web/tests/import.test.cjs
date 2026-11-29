const assert = require("node:assert/strict");
const { readdirSync, readFileSync } = require("node:fs");
const path = require("node:path");
const { test } = require("node:test");
const ts = require("typescript");
const xlsx = require("xlsx");

if (!require.extensions[".ts"]) {
  require.extensions[".ts"] = (module, filename) => {
    const { outputText } = ts.transpileModule(readFileSync(filename, "utf8"), {
      compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022 },
    });
    module._compile(outputText, filename);
  };
}

const { importModelFromFile } = require("../components/cockpit/mathUtils.ts");

const ROOT_DIR = path.resolve(__dirname, "..", "..");
const EXAMPLES_DIR = path.join(ROOT_DIR, "examples");
const EXERCISES_DIR = path.join(ROOT_DIR, "ejercicios");
const TEMPLATE_PATH = path.join(ROOT_DIR, "web", "public", "plantilla-ejercicio-iad.xlsx");

function fileFromBuffer(buffer, name) {
  return new File([buffer], name);
}

test("los 6 ejercicios .xlsx de ejercicios/ se importan fielmente frente a examples/*.json", async () => {
  const jsonFiles = readdirSync(EXAMPLES_DIR).filter((f) => f.endsWith(".json")).sort();
  assert.equal(jsonFiles.length, 6);

  for (const jsonName of jsonFiles) {
    const expected = JSON.parse(readFileSync(path.join(EXAMPLES_DIR, jsonName), "utf8").replace(/^\uFEFF/, ""));
    const xlsxName = jsonName.replace(/\.json$/i, ".xlsx");
    const xlsxBuf = readFileSync(path.join(EXERCISES_DIR, xlsxName));
    const imported = await importModelFromFile(fileFromBuffer(xlsxBuf, xlsxName));

    assert.equal(imported.model.name, expected.name, `${xlsxName}: nombre`);
    assert.equal(imported.model.description, expected.description, `${xlsxName}: descripcion`);
    assert.equal(imported.model.reference ?? undefined, expected.reference ?? undefined, `${xlsxName}: referencia`);
    assert.equal(imported.model.pareto_seed ?? 42, expected.pareto_seed ?? 42, `${xlsxName}: semilla`);

    assert.equal(imported.model.variables.length, expected.variables.length, `${xlsxName}: # variables`);
    imported.model.variables.forEach((v, idx) => {
      const ev = expected.variables[idx];
      assert.equal(v.name, ev.name, `${xlsxName}: var ${idx} nombre`);
      assert.equal(v.var_type, ev.var_type, `${xlsxName}: var ${idx} tipo`);
      assert.equal(v.lower_bound, ev.lower_bound ?? 0, `${xlsxName}: var ${idx} lb`);
      assert.equal(v.upper_bound, ev.upper_bound ?? null, `${xlsxName}: var ${idx} ub`);
    });

    assert.equal(imported.model.objectives.length, expected.objectives.length, `${xlsxName}: # objetivos`);
    imported.model.objectives.forEach((o, idx) => {
      const eo = expected.objectives[idx];
      assert.equal(o.name, eo.name, `${xlsxName}: obj ${idx} nombre`);
      assert.equal(o.sense, eo.sense, `${xlsxName}: obj ${idx} sentido`);
      o.coefficients.forEach((c, cIdx) => {
        assert.ok(Math.abs(c - eo.coefficients[cIdx]) <= 1e-9, `${xlsxName}: obj ${idx} coef ${cIdx}`);
      });
    });

    assert.equal(imported.model.constraints.length, expected.constraints.length, `${xlsxName}: # restricciones`);
    imported.model.constraints.forEach((con, idx) => {
      const econ = expected.constraints[idx];
      assert.equal(con.name, econ.name, `${xlsxName}: con ${idx} nombre`);
      assert.equal(con.sense, econ.sense, `${xlsxName}: con ${idx} sentido`);
      assert.ok(Math.abs(con.rhs - econ.rhs) <= 1e-9, `${xlsxName}: con ${idx} rhs`);
      con.coefficients.forEach((c, cIdx) => {
        assert.ok(Math.abs(c - econ.coefficients[cIdx]) <= 1e-9, `${xlsxName}: con ${idx} coef ${cIdx}`);
      });
    });

    const expectedWeights = expected.weights ?? Array(expected.objectives.length).fill(1 / expected.objectives.length);
    imported.weights.forEach((w, idx) => {
      assert.ok(Math.abs(w - expectedWeights[idx]) <= 1e-6, `${xlsxName}: peso ${idx}`);
    });
  }
});

test("plantilla-ejercicio-iad.xlsx rechaza hoja en blanco y su hoja Ejemplo_Papel es importable", async () => {
  const buf = readFileSync(TEMPLATE_PATH);
  await assert.rejects(
    () => importModelFromFile(fileFromBuffer(buf, "plantilla-ejercicio-iad.xlsx")),
    /Escribe el nombre del objetivo/
  );

  // Copiar Ejemplo_Papel como hoja Modelo verifica compatibilidad de la referencia incluida
  const wb = xlsx.read(buf, { type: "buffer" });
  const copyWb = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(copyWb, wb.Sheets["Ejemplo_Papel"], "Modelo");
  const out = xlsx.write(copyWb, { type: "buffer", bookType: "xlsx" });
  const parsed = await importModelFromFile(fileFromBuffer(out, "papel_desde_plantilla.xlsx"));
  assert.equal(parsed.model.variables.length, 12);
  assert.equal(parsed.model.objectives.length, 2);
  assert.equal(parsed.model.constraints.length, 7);
});

test("importador Excel soporta comas decimales, operadores Unicode, columnas reservadas y pesos vacios", async () => {
  const ws = xlsx.utils.aoa_to_sheet([
    ["Banner", "Test"],
    ["Seccion", "Nombre", "Tipo_o_Sentido", "Min_o_RHS", "Max_o_Peso", "Coef: Seccion", "Coef: Max", "x_int"],
    ["Meta", "Caso Decimal & Reservado", "Enunciado con coma", 77, "Fuente UNAL"],
    ["Variable", "Seccion", "binaria", -5, 9],
    ["Variable", "Max", "continuous", "-∞", "+inf"],
    ["Variable", "x_int", "entera", "", 10],
    ["Objetivo", "Utilidad", "max", "", "", "1,5", "-2,25", 3],
    ["Objetivo", "Impacto", "minimizar", "", "", 4, 0, "0,5"],
    ["Restriccion", "Igualdad", "=", "12,5", "", 1, 1, 0],
    ["Restriccion", "Tope", "≥", 2, "", 0, 1, 1],
  ]);
  const wb = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(wb, ws, "Modelo");
  const xlsxBuf = xlsx.write(wb, { type: "buffer", bookType: "xlsx" });

  const fromXlsx = await importModelFromFile(fileFromBuffer(xlsxBuf, "adversarial.xlsx"));
  assert.equal(fromXlsx.model.name, "Caso Decimal & Reservado");
  assert.equal(fromXlsx.model.pareto_seed, 77);
  assert.equal(fromXlsx.model.reference, "Fuente UNAL");
  assert.deepEqual(fromXlsx.model.variables, [
    { name: "Seccion", var_type: "binary", lower_bound: 0, upper_bound: 1 },
    { name: "Max", var_type: "continuous", lower_bound: null, upper_bound: null },
    { name: "x_int", var_type: "integer", lower_bound: 0, upper_bound: 10 },
  ]);
  assert.deepEqual(fromXlsx.model.objectives.map((o) => [o.sense, o.coefficients]), [
    ["maximize", [1.5, -2.25, 3]],
    ["minimize", [4, 0, 0.5]],
  ]);
  assert.deepEqual(fromXlsx.model.constraints.map((c) => [c.sense, c.rhs, c.coefficients]), [
    ["==", 12.5, [1, 1, 0]],
    [">=", 2, [0, 1, 1]],
  ]);
  assert.deepEqual(fromXlsx.weights, [0.5, 0.5]);
});

test("importador rechaza formatos distintos a .xlsx, pesos inconsistentes, columnas ambiguas o archivos corruptos", async () => {
  const buildXlsx = (rows) => {
    const wb = xlsx.utils.book_new();
    xlsx.utils.book_append_sheet(wb, xlsx.utils.aoa_to_sheet(rows), "Modelo");
    return xlsx.write(wb, { type: "buffer", bookType: "xlsx" });
  };

  await assert.rejects(
    () => importModelFromFile(fileFromBuffer(Buffer.from("not a zip"), "roto.xlsx")),
    /no es un libro Excel/
  );
  for (const [ext, content] of [
    ["modelo.txt", "texto"],
    ["modelo.json", "{}"],
    ["modelo.csv", "Seccion,Nombre"],
  ]) {
    await assert.rejects(
      () => importModelFromFile(fileFromBuffer(Buffer.from(content), ext)),
      /formato oficial de Excel \(\.xlsx\)/
    );
  }

  await assert.rejects(
    () => importModelFromFile(fileFromBuffer(buildXlsx([
      ["Seccion", "Nombre", "Tipo_o_Sentido", "Min_o_RHS", "Max_o_Peso", "x1"],
      ["Variable", "x1", "continuous", 0, 10],
      ["Objetivo", "Z1", "maximize", "", 0.5, 1],
      ["Objetivo", "Z2", "minimize", "", "", 2],
    ]), "pesos.xlsx")),
    /Completa todos los pesos/
  );

  await assert.rejects(
    () => importModelFromFile(fileFromBuffer(buildXlsx([
      ["Seccion", "Nombre", "Tipo_o_Sentido", "Min_o_RHS", "Max_o_Peso"],
      ["Variable", "Max", "continuous", 0, 10],
      ["Objetivo", "Z1", "maximize", "", 0.5],
      ["Objetivo", "Z2", "minimize", "", 0.5],
    ]), "reservada.xlsx")),
    /columna de coeficientes inequívoca/
  );
});

test("Excel con fórmulas sin caché, fórmulas evaluadas y validación estricta de estructura", async () => {
  const wsUncached = xlsx.utils.aoa_to_sheet([
    ["Seccion", "Nombre", "Tipo_o_Sentido", "Min_o_RHS", "Max_o_Peso", "x1", "x2"],
    ["Variable", "x1", "continuous", 0, 10],
    ["Variable", "x2", "continuous", 0, 10],
    ["Objetivo", "Z1", "maximize", "", 0.5, 2, 3],
    ["Objetivo", "Z2", "minimize", "", 0.5, 1, 1],
    ["Restriccion", "R1", "<=", 5, "", { t: "n", f: "1/53" }, 1],
  ]);
  const wbUncached = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(wbUncached, wsUncached, "Modelo");
  await assert.rejects(
    () => importModelFromFile(fileFromBuffer(xlsx.write(wbUncached, { type: "buffer", bookType: "xlsx" }), "uncached.xlsx")),
    /fórmula sin valor calculado/
  );

  // Fórmula estilo openpyxl sin <v> cacheado (stub t: "z"): nunca debe convertirse en 0 silenciosamente
  const wsStubUncached = xlsx.utils.aoa_to_sheet([
    ["Seccion", "Nombre", "Tipo_o_Sentido", "Min_o_RHS", "Max_o_Peso", "x1", "x2"],
    ["Variable", "x1", "continuous", 0, 10],
    ["Variable", "x2", "continuous", 0, 10],
    ["Objetivo", "Z1", "maximize", "", 0.5, { t: "z", f: "38*2" }, 3],
    ["Objetivo", "Z2", "minimize", "", 0.5, 1, 1],
    ["Restriccion", "R1", "<=", 5, "", 1, 1],
  ]);
  const wbStubUncached = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(wbStubUncached, wsStubUncached, "Modelo");
  await assert.rejects(
    () => importModelFromFile(fileFromBuffer(xlsx.write(wbStubUncached, { type: "buffer", bookType: "xlsx" }), "stub_uncached.xlsx")),
    /fórmula sin valor calculado \(F4\)/
  );

  // Fórmula cacheada cuyo resultado real es 0 sí debe aceptarse normalmente
  const wsCachedZero = xlsx.utils.aoa_to_sheet([
    ["Seccion", "Nombre", "Tipo_o_Sentido", "Min_o_RHS", "Max_o_Peso", "x1", "x2"],
    ["Variable", "x1", "continuous", 0, 10],
    ["Variable", "x2", "continuous", 0, 10],
    ["Objetivo", "Z1", "maximize", "", 0.5, { t: "n", f: "1-1", v: 0 }, 3],
    ["Objetivo", "Z2", "minimize", "", 0.5, 1, 1],
    ["Restriccion", "R1", "<=", 5, "", 1, 1],
  ]);
  const wbCachedZero = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(wbCachedZero, wsCachedZero, "Modelo");
  const parsedCachedZero = await importModelFromFile(
    fileFromBuffer(xlsx.write(wbCachedZero, { type: "buffer", bookType: "xlsx" }), "cached_zero.xlsx")
  );
  assert.equal(parsedCachedZero.model.objectives[0].coefficients[0], 0);

  // Error de fórmula Excel (t: "e", p. ej. #DIV/0!) debe rechazarse en lugar de convertirse en 0
  const wsFormulaError = xlsx.utils.aoa_to_sheet([
    ["Seccion", "Nombre", "Tipo_o_Sentido", "Min_o_RHS", "Max_o_Peso", "x1", "x2"],
    ["Variable", "x1", "continuous", 0, 10],
    ["Variable", "x2", "continuous", 0, 10],
    ["Objetivo", "Z1", "maximize", "", 0.5, { t: "e", f: "1/0", v: 0x07, w: "#DIV/0!" }, 3],
    ["Objetivo", "Z2", "minimize", "", 0.5, 1, 1],
    ["Restriccion", "R1", "<=", 5, "", 1, 1],
  ]);
  const wbFormulaError = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(wbFormulaError, wsFormulaError, "Modelo");
  await assert.rejects(
    () => importModelFromFile(fileFromBuffer(xlsx.write(wbFormulaError, { type: "buffer", bookType: "xlsx" }), "err_div0.xlsx")),
    /error de Excel en F4/
  );

  // Cabeceras acentuadas, variable homónima "Seccion" y descripción Meta vacía preservada
  const wsAccented = xlsx.utils.aoa_to_sheet([
    ["Sección", "Nombre", "Tipo_o_Sentido", "Mín_o_RHS", "Máx_o_Peso", "Seccion", "x2"],
    ["Meta", "Accented Model", "", 9, "Ref UNAL"],
    ["Variable", "Seccion", "continuous", 0, 10],
    ["Variable", "x2", "continuous", 0, 10],
    ["Objetivo", "Z1", "maximize", "", 0.5, 4, 2],
    ["Objetivo", "Z2", "minimize", "", 0.5, 1, 3],
    ["Restriccion", "R1", "<=", 8, "", 1, 1],
  ]);
  const wbAccented = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(wbAccented, wsAccented, "Modelo");
  const parsedAccented = await importModelFromFile(
    fileFromBuffer(xlsx.write(wbAccented, { type: "buffer", bookType: "xlsx" }), "accented.xlsx")
  );
  assert.equal(parsedAccented.model.name, "Accented Model");
  assert.equal(parsedAccented.model.description, "");
  assert.equal(parsedAccented.model.variables[0].name, "Seccion");
  assert.deepEqual(parsedAccented.model.objectives[0].coefficients, [4, 2]);

  const wsCached = xlsx.utils.aoa_to_sheet([
    ["Seccion", "Nombre", "Tipo_o_Sentido", "Min_o_RHS", "Max_o_Peso", "x1", "x2"],
    ["Variable", "x1", "continuous", 0, 10],
    ["Variable", "x2", "continuous", 0, 10],
    ["Objetivo", "Z1", "maximize", "", 0.5, 2, 3],
    ["Objetivo", "Z2", "minimize", "", 0.5, 1, 1],
    ["Restriccion", "R1", "<=", 5, "", { t: "n", f: "1/2", v: 0.5 }, 1],
  ]);
  const wbCached = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(wbCached, wsCached, "Modelo");
  const parsedCached = await importModelFromFile(
    fileFromBuffer(xlsx.write(wbCached, { type: "buffer", bookType: "xlsx" }), "cached.xlsx")
  );
  assert.equal(parsedCached.model.constraints[0].coefficients[0], 0.5);

  const wbBadBounds = xlsx.utils.book_new();
  xlsx.utils.book_append_sheet(wbBadBounds, xlsx.utils.aoa_to_sheet([
    ["Seccion", "Nombre", "Tipo_o_Sentido", "Min_o_RHS", "Max_o_Peso", "x1"],
    ["Variable", "x1", "continuous", 20, 10],
    ["Objetivo", "Z1", "max", "", 0.5, 2],
    ["Objetivo", "Z2", "min", "", 0.5, 3],
  ]), "Modelo");
  await assert.rejects(
    () => importModelFromFile(fileFromBuffer(xlsx.write(wbBadBounds, { type: "buffer", bookType: "xlsx" }), "bad_bounds.xlsx")),
    /supera a la máxima/
  );
});
