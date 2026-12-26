// Đọc chữ in trên ảnh bằng Vision của macOS, ngoại tuyến. Mỗi ảnh được đọc nguyên khổ rồi đọc lại bốn ô phóng to gấp đôi: lần đọc nguyên khổ
// ngày 26/12/2026 đã bỏ sót một mã người bệnh in nhỏ. In mỗi dòng: tên tệp <TAB> chữ. Ảnh không mở được ⇒ dòng «tên <TAB> !KHONG_MO_DUOC».
import AppKit
import Foundation
import Vision

func doc(_ anh: CGImage) -> [String] {
    let y = VNRecognizeTextRequest()
    y.recognitionLevel = .accurate
    y.usesLanguageCorrection = false
    y.minimumTextHeight = 0.006
    do { try VNImageRequestHandler(cgImage: anh).perform([y]) } catch { return ["!KHONG_DOC_DUOC"] }
    return (y.results ?? []).compactMap { $0.topCandidates(1).first?.string }
}

func phong(_ a: CGImage) -> CGImage? {
    let w = a.width * 2, h = a.height * 2
    guard let c = CGContext(data: nil, width: w, height: h, bitsPerComponent: 8, bytesPerRow: 0, space: CGColorSpaceCreateDeviceRGB(),
                            bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { return nil }
    c.interpolationQuality = .high
    c.draw(a, in: CGRect(x: 0, y: 0, width: w, height: h))
    return c.makeImage()
}

for p in CommandLine.arguments.dropFirst() {
    autoreleasepool {
        let ten = (p as NSString).lastPathComponent
        guard let im = NSImage(contentsOfFile: p), let cg = im.cgImage(forProposedRect: nil, context: nil, hints: nil) else {
            print("\(ten)\t!KHONG_MO_DUOC")
            return
        }
        var chu = doc(cg)
        let rw = cg.width * 55 / 100, rh = cg.height * 55 / 100
        for (x, y) in [(0, 0), (cg.width - rw, 0), (0, cg.height - rh), (cg.width - rw, cg.height - rh)] {
            if let o = cg.cropping(to: CGRect(x: x, y: y, width: rw, height: rh)), let to = phong(o) { chu += doc(to) }
        }
        if chu.isEmpty { print("\(ten)\t") }
        for t in chu { print("\(ten)\t\(t)") }
    }
}
