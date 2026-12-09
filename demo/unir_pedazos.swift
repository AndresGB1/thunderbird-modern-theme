// Une 4 ampliaciones (zoom) de la pantalla que se solapan un poco (2 arriba, 2 abajo) en una sola
// imagen, sin costuras.
//
// Las ampliaciones no caen exactamente donde se pidieron (se corren uno o dos píxeles), y si se pegan
// borde con borde queda una línea y el texto se ve doble en la unión. Por eso se capturan solapadas y
// este script:
//   1. busca el corrimiento exacto de cada pedazo comparando los píxeles del solape (hasta ±10);
//      el de abajo a la derecha se alinea con sus dos vecinos a la vez;
//   2. corta por la fila y las columnas del solape donde los pedazos más coinciden, para que ningún
//      corte parta texto que no calce.
//
// Uso:
//   swiftc -O demo/unir_pedazos.swift -o /tmp/unir
//   /tmp/unir salida.png ANCHO ALTO arriba-izq.jpg arriba-der.jpg abajo-izq.jpg abajo-der.jpg X Y
// ANCHO y ALTO: tamaño de la imagen final en píxeles. X: dónde empiezan, más o menos, los pedazos de la
// derecha; Y: dónde empiezan los de abajo (en píxeles). Los 4 pedazos deben tener la misma escala (las
// ampliaciones del mismo tamaño la tienen). El resultado se le pasa a marco_mac.swift como un solo
// pedazo que cubre toda la ventana.

import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

struct Pieza {
  let ancho: Int, alto: Int
  let px: [UInt8]
  var x = 0, y = 0
  func cubre(_ cx: Int, _ cy: Int) -> Bool {
    cx >= x && cy >= y && cx < x + ancho && cy < y + alto
  }
  // Brillo en coordenadas de la imagen final (fuera del pedazo, el borde más cercano)
  func brillo(_ cx: Int, _ cy: Int) -> Int {
    let i = indice(cx, cy)
    return Int(px[i]) * 3 + Int(px[i + 1]) * 6 + Int(px[i + 2])
  }
  func indice(_ cx: Int, _ cy: Int) -> Int {
    let lx = min(max(cx - x, 0), ancho - 1), ly = min(max(cy - y, 0), alto - 1)
    return (ly * ancho + lx) * 4
  }
}

func cargar(_ ruta: String) -> Pieza {
  guard let fuente = CGImageSourceCreateWithURL(URL(fileURLWithPath: ruta) as CFURL, nil),
    let img = CGImageSourceCreateImageAtIndex(fuente, 0, nil)
  else { fatalError("No se pudo abrir \(ruta)") }
  let (w, h) = (img.width, img.height)
  var px = [UInt8](repeating: 0, count: w * h * 4)
  px.withUnsafeMutableBytes { buf in
    let ctx = CGContext(
      data: buf.baseAddress, width: w, height: h, bitsPerComponent: 8, bytesPerRow: w * 4,
      space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
    ctx.draw(img, in: CGRect(x: 0, y: 0, width: w, height: h))
  }
  return Pieza(ancho: w, alto: h, px: px)
}

let a = CommandLine.arguments
guard a.count == 10 else {
  print("Uso: unir salida.png ANCHO ALTO arriba-izq.jpg arriba-der.jpg abajo-izq.jpg abajo-der.jpg X Y")
  exit(1)
}
let (anchoTotal, altoTotal) = (Int(a[2])!, Int(a[3])!)
var p = a[4...7].map { cargar($0) }
let (nx, ny) = (Int(Double(a[8])!.rounded()), Int(Double(a[9])!.rounded()))
p[1].x = nx
p[2].y = ny
(p[3].x, p[3].y) = (nx, ny)

// Diferencia media entre dos pedazos en la parte que comparten (dejando un margen)
func diferencia(_ u: Pieza, _ v: Pieza) -> (suma: Int, n: Int) {
  let m = 18, paso = 3
  let x0 = max(u.x, v.x) + m, x1 = min(u.x + u.ancho, v.x + v.ancho) - m
  let y0 = max(u.y, v.y) + m, y1 = min(u.y + u.alto, v.y + v.alto) - m
  guard x1 > x0, y1 > y0 else { return (0, 0) }
  var suma = 0, n = 0
  for cy in stride(from: y0, to: y1, by: paso) {
    for cx in stride(from: x0, to: x1, by: paso) { suma += abs(u.brillo(cx, cy) - v.brillo(cx, cy)); n += 1 }
  }
  return (suma, n)
}

// 1. Alinear: B con A, C con A, D con B y C a la vez
for (i, refs) in [(1, [0]), (2, [0]), (3, [1, 2])] {
  let base = (p[i].x, p[i].y)
  var mejor = (x: base.0, y: base.1, error: Double.infinity)
  for dy in -10...10 {
    for dx in -10...10 {
      (p[i].x, p[i].y) = (base.0 + dx, base.1 + dy)
      var suma = 0, n = 0
      for r in refs { let d = diferencia(p[r], p[i]); suma += d.suma; n += d.n }
      let error = n > 0 ? Double(suma) / Double(n) : .infinity
      if error < mejor.error { mejor = (p[i].x, p[i].y, error) }
    }
  }
  (p[i].x, p[i].y) = (mejor.x, mejor.y)
  print("pedazo \(i + 1): en \(mejor.x), \(mejor.y) (diferencia media \(String(format: "%.2f", mejor.error / 10)))")
}

// 2. Elegir los cortes donde los pedazos más coinciden
func mejorCorte(_ desde: Int, _ hasta: Int, _ costo: (Int) -> Int) -> Int {
  var mejor = (desde + hasta) / 2, menor = Int.max
  for k in desde..<hasta { let c = costo(k); if c < menor { (mejor, menor) = (k, c) } }
  return mejor
}
let margen = 6
let medioX = (max(p[1].x, p[3].x) + min(p[0].x + p[0].ancho, p[2].x + p[2].ancho)) / 2
let corteY = mejorCorte(
  max(p[2].y, p[3].y) + margen, min(p[0].y + p[0].alto, p[1].y + p[1].alto) - margen
) { y in
  (0..<anchoTotal).reduce(0) { s, x in
    let (arriba, abajo) = x < medioX ? (p[0], p[2]) : (p[1], p[3])
    return s + abs(arriba.brillo(x, y) - abajo.brillo(x, y))
  }
}
let corteXArriba = mejorCorte(p[1].x + margen, p[0].x + p[0].ancho - margen) { x in
  (0..<corteY).reduce(0) { s, y in s + abs(p[0].brillo(x, y) - p[1].brillo(x, y)) }
}
let corteXAbajo = mejorCorte(p[3].x + margen, p[2].x + p[2].ancho - margen) { x in
  (corteY..<altoTotal).reduce(0) { s, y in s + abs(p[2].brillo(x, y) - p[3].brillo(x, y)) }
}
print("cortes: fila \(corteY), columna \(corteXArriba) arriba y \(corteXAbajo) abajo")

// 3. Pegar (los pocos píxeles del borde que un pedazo corrido no alcanza repiten el borde)
var salida = [UInt8](repeating: 0, count: anchoTotal * altoTotal * 4)
for cy in 0..<altoTotal {
  for cx in 0..<anchoTotal {
    let pieza = cy < corteY ? (cx < corteXArriba ? p[0] : p[1]) : (cx < corteXAbajo ? p[2] : p[3])
    let i = pieza.indice(cx, cy), o = (cy * anchoTotal + cx) * 4
    for c in 0..<4 { salida[o + c] = pieza.px[i + c] }
  }
}

let imagen = salida.withUnsafeMutableBytes { buf -> CGImage in
  CGContext(
    data: buf.baseAddress, width: anchoTotal, height: altoTotal, bitsPerComponent: 8, bytesPerRow: anchoTotal * 4,
    space: CGColorSpace(name: CGColorSpace.sRGB)!, bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!.makeImage()!
}
let destino = CGImageDestinationCreateWithURL(URL(fileURLWithPath: a[1]) as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(destino, imagen, nil)
guard CGImageDestinationFinalize(destino) else { fatalError("No se pudo guardar \(a[1])") }
print("Guardada \(a[1]) (\(anchoTotal)×\(altoTotal))")
