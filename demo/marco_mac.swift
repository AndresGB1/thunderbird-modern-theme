// Arma la captura "bonita" del README: la ventana de Thunderbird con esquinas redondeadas y sombra,
// sobre un fondo de degradado como los de macOS.
//
// La ventana se puede pasar en varios pedazos (por ejemplo, ampliaciones de la herramienta de
// capturas, que salen con más resolución que una captura entera) y aquí se vuelven a unir.
//
// Uso:
//   swift demo/marco_mac.swift salida.png ANCHO ALTO ESCALA pedazo.jpg:X:Y:W:H [pedazo2.jpg:X:Y:W:H ...]
// ANCHO y ALTO son el tamaño de la ventana en puntos; ESCALA, cuántos píxeles por punto tendrá la
// imagen (2 = Retina); X, Y, W, H, la parte de la ventana (en puntos, desde arriba a la izquierda)
// que cubre cada pedazo.
// Luego, para el README: sips -s format jpeg -s formatOptions 82 salida.png --out capturas/...jpg

import CoreGraphics
import Foundation
import ImageIO
import UniformTypeIdentifiers

func cargar(_ ruta: String) -> CGImage {
  guard let fuente = CGImageSourceCreateWithURL(URL(fileURLWithPath: ruta) as CFURL, nil),
    let imagen = CGImageSourceCreateImageAtIndex(fuente, 0, nil)
  else { fatalError("No se pudo abrir \(ruta)") }
  return imagen
}

func lienzo(_ ancho: Int, _ alto: Int) -> CGContext {
  CGContext(
    data: nil, width: ancho, height: alto, bitsPerComponent: 8, bytesPerRow: 0,
    space: CGColorSpace(name: CGColorSpace.sRGB)!,
    bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue)!
}

func color(_ hex: UInt32, _ alfa: CGFloat = 1) -> CGColor {
  CGColor(
    srgbRed: CGFloat((hex >> 16) & 0xFF) / 255, green: CGFloat((hex >> 8) & 0xFF) / 255,
    blue: CGFloat(hex & 0xFF) / 255, alpha: alfa)
}

let args = CommandLine.arguments
guard args.count >= 6 else {
  print("Uso: swift marco_mac.swift salida.png ANCHO ALTO ESCALA pedazo.jpg:X:Y:W:H ...")
  exit(1)
}
let salida = args[1]
let anchoPt = Double(args[2])!, altoPt = Double(args[3])!, escala = Double(args[4])!
let anchoVentana = Int(anchoPt * escala), altoVentana = Int(altoPt * escala)

// 1. Unir los pedazos de la ventana (CoreGraphics cuenta Y desde abajo)
let ventanaCtx = lienzo(anchoVentana, altoVentana)
ventanaCtx.interpolationQuality = .high
for pedazo in args[5...] {
  let partes = pedazo.split(separator: ":").map(String.init)
  let (x, y, w, h) = (Double(partes[1])!, Double(partes[2])!, Double(partes[3])!, Double(partes[4])!)
  let rect = CGRect(x: x * escala, y: (altoPt - y - h) * escala, width: w * escala, height: h * escala)
  ventanaCtx.draw(cargar(partes[0]), in: rect)
}
let ventana = ventanaCtx.makeImage()!

// 2. Fondo, sombra y esquinas
let s = escala
let margen = 70.0 * s
let ancho = anchoVentana + Int(2 * margen), alto = altoVentana + Int(2 * margen)
let ctx = lienzo(ancho, alto)
let todo = CGRect(x: 0, y: 0, width: ancho, height: alto)

// Degradado en diagonal (azul, violeta, rosado, durazno) con dos brillos suaves encima
let degradado = CGGradient(
  colorsSpace: CGColorSpace(name: CGColorSpace.sRGB)!,
  colors: [color(0x1E3A8A), color(0x6D28D9), color(0xDB2777), color(0xFDBA74)] as CFArray,
  locations: [0, 0.38, 0.72, 1])!
ctx.drawLinearGradient(
  degradado, start: CGPoint(x: 0, y: Double(alto)), end: CGPoint(x: Double(ancho), y: 0), options: [])
for (centro, radio, hex, alfa) in [
  (CGPoint(x: Double(ancho) * 0.18, y: Double(alto) * 0.85), Double(ancho) * 0.55, UInt32(0x60A5FA), 0.55),
  (CGPoint(x: Double(ancho) * 0.9, y: Double(alto) * 0.1), Double(ancho) * 0.45, UInt32(0xFDE68A), 0.45),
] {
  let brillo = CGGradient(
    colorsSpace: CGColorSpace(name: CGColorSpace.sRGB)!,
    colors: [color(hex, alfa), color(hex, 0)] as CFArray, locations: [0, 1])!
  ctx.drawRadialGradient(
    brillo, startCenter: centro, startRadius: 0, endCenter: centro, endRadius: radio, options: [])
}

let marco = CGRect(x: margen, y: margen, width: Double(anchoVentana), height: Double(altoVentana))
// Radio de las esquinas de las ventanas de macOS 26/27 (medido en las capturas: unos 20 puntos).
// Con menos se cuelan pedacitos del escritorio en las esquinas.
let radio = 20.0 * s
let forma = CGPath(roundedRect: marco, cornerWidth: radio, cornerHeight: radio, transform: nil)

// Sombra grande y difusa, y otra corta más oscura, como las ventanas de macOS
for (desplazamiento, difuminado, alfa) in [(-28.0, 70.0, 0.45), (-4.0, 10.0, 0.25)] {
  ctx.saveGState()
  ctx.setShadow(
    offset: CGSize(width: 0, height: desplazamiento * s), blur: difuminado * s, color: color(0x000000, alfa))
  ctx.addPath(forma)
  ctx.setFillColor(color(0xFFFFFF))
  ctx.fillPath()
  ctx.restoreGState()
}

ctx.saveGState()
ctx.addPath(forma)
ctx.clip()
ctx.interpolationQuality = .high
ctx.draw(ventana, in: marco)
ctx.restoreGState()

// Borde fino
ctx.addPath(forma)
ctx.setStrokeColor(color(0x000000, 0.18))
ctx.setLineWidth(1 * s)
ctx.strokePath()

let destino = CGImageDestinationCreateWithURL(
  URL(fileURLWithPath: salida) as CFURL, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(destino, ctx.makeImage()!, nil)
guard CGImageDestinationFinalize(destino) else { fatalError("No se pudo guardar \(salida)") }
print("Guardada \(salida) (\(ancho)×\(alto))")
