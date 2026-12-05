// ocr <image>: prints {"w", "h", "lines": [{"text", "x", "y", "w", "h"}]}, the text Apple's Vision framework
// recognizes, with pixel boxes (x, y from the top left). macOS only; built by video.py with swiftc on first use.
// Vision at .accurate can return nothing at all for a large frame whose crops read fine, so an empty result is
// read again as two overlapping halves along the longer side, twice over at most.
import Foundation
import ImageIO
import Vision
guard CommandLine.arguments.count == 2 else {
    FileHandle.standardError.write("usage: ocr <picture>\n".data(using: .utf8)!)
    exit(2)
}
let url = URL(fileURLWithPath: CommandLine.arguments[1])
// ImageIO reads the file's own pixels; NSImage would treat a name ending in @2x as half-size points.
guard let source = CGImageSourceCreateWithURL(url as CFURL, nil),
      let cg = CGImageSourceCreateImageAtIndex(source, 0, nil) else {
    FileHandle.standardError.write("cannot read the picture \(url.path)\n".data(using: .utf8)!)
    exit(1)
}

func read(_ cg: CGImage, _ ox: Double, _ oy: Double, depth: Int) -> [[String: Any]] {
    let W = Double(cg.width), H = Double(cg.height)
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.usesLanguageCorrection = false
    try? VNImageRequestHandler(cgImage: cg).perform([req])
    var out: [[String: Any]] = []
    for o in req.results ?? [] {
        guard let c = o.topCandidates(1).first else { continue }
        let b = o.boundingBox
        out.append(["text": c.string, "x": ox + b.minX * W, "y": oy + (1 - b.maxY) * H, "w": b.width * W, "h": b.height * H])
    }
    if !out.isEmpty || depth == 0 || max(W, H) < 1200 { return out }
    // Each half keeps the lines whose middle is on its side of the cut; the overlap lets a line on the cut read whole.
    let wide = W >= H, side = wide ? W : H, cut = side / 2, pad = side * 0.06
    var all: [[String: Any]] = []
    for (lo, hi) in [(0.0, cut + pad), (cut - pad, side)] {
        let r = wide ? CGRect(x: lo, y: 0, width: hi - lo, height: H) : CGRect(x: 0, y: lo, width: W, height: hi - lo)
        guard let part = cg.cropping(to: r) else { continue }
        for l in read(part, ox + Double(r.minX), oy + Double(r.minY), depth: depth - 1) {
            let mid = wide ? (l["x"] as! Double) - ox + (l["w"] as! Double) / 2 : (l["y"] as! Double) - oy + (l["h"] as! Double) / 2
            if (lo == 0) == (mid < cut) { all.append(l) }
        }
    }
    return all
}

let lines = read(cg, 0, 0, depth: 2)
print(String(data: try JSONSerialization.data(withJSONObject: ["w": Double(cg.width), "h": Double(cg.height), "lines": lines]), encoding: .utf8)!)
