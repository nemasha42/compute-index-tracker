// Usage: ocr image... > ocr.jsonl   (macOS Vision; one JSON line per image)
import Foundation
import Vision
import AppKit

for path in CommandLine.arguments.dropFirst() {
    guard let image = NSImage(contentsOfFile: path),
          let cg = image.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
        FileHandle.standardError.write("cannot read \(path)\n".data(using: .utf8)!)
        continue
    }
    let w = Double(cg.width), h = Double(cg.height)
    var items: [[String: Any]] = []
    // Extra passes on the enlarged left and right value-axis strips: short labels are sometimes missed.
    for (rect, scale) in [(CGRect(x: 0, y: 0, width: w, height: h), 1), (CGRect(x: 0, y: 640, width: 300, height: 700), 3),
                          (CGRect(x: w - 620, y: 640, width: 260, height: 700), 3)] {
        guard let cropped = cg.cropping(to: rect),
              let context = CGContext(data: nil, width: cropped.width * scale, height: cropped.height * scale,
                                      bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                                      bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else { continue }
        context.interpolationQuality = .high
        context.draw(cropped, in: CGRect(x: 0, y: 0, width: cropped.width * scale, height: cropped.height * scale))
        guard let picture = context.makeImage() else { continue }
        let request = VNRecognizeTextRequest()
        request.recognitionLevel = .accurate
        request.usesLanguageCorrection = false
        do { try VNImageRequestHandler(cgImage: picture, options: [:]).perform([request]) }
        catch { FileHandle.standardError.write("ocr failed \(path): \(error)\n".data(using: .utf8)!); continue }
        for obs in request.results ?? [] {
            guard let top = obs.topCandidates(1).first else { continue }
            let b = obs.boundingBox
            items.append(["t": top.string,
                          "x": Double(rect.minX) + b.minX * Double(rect.width),
                          "y": Double(rect.minY) + (1 - b.maxY) * Double(rect.height),
                          "w": b.width * Double(rect.width), "h": b.height * Double(rect.height)])
        }
    }
    let line: [String: Any] = ["file": URL(fileURLWithPath: path).lastPathComponent, "width": w, "height": h, "items": items]
    let data = try! JSONSerialization.data(withJSONObject: line)
    print(String(data: data, encoding: .utf8)!)
}
