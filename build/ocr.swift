import Foundation
import Vision
let root = URL(fileURLWithPath: CommandLine.arguments[1]), out = URL(fileURLWithPath: CommandLine.arguments[2])
let fm = FileManager.default
for case let f as String in fm.enumerator(atPath: root.path)! {
  if !(f.hasSuffix(".jp2") || f.hasSuffix(".png") || f.hasSuffix(".jpg") || f.hasSuffix(".jpeg")) { continue }
  autoreleasepool {
    let req = VNRecognizeTextRequest()
    req.recognitionLevel = .accurate
    req.recognitionLanguages = ["en-US"]
    var text = ""
    do { try VNImageRequestHandler(url: root.appendingPathComponent(f)).perform([req])
         text = (req.results ?? []).compactMap { $0.topCandidates(1).first?.string }.joined(separator: "\n") }
    catch { print("FAILED", f, error) }
    let dest = out.appendingPathComponent((f as NSString).deletingPathExtension + ".txt")
    try! fm.createDirectory(at: dest.deletingLastPathComponent(), withIntermediateDirectories: true)
    try! text.write(to: dest, atomically: true, encoding: .utf8)
  }
}
