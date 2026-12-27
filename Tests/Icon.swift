// macOS: swift Tests/Icon.swift path/to/KIX.app
// Inspect the Finder-visible default icon. Never re-register the bundle or reset icon services.
import AppKit

func fail(_ message: String) -> Never {
    FileHandle.standardError.write(Data("Icon audit failed: \(message)\n".utf8))
    exit(1)
}

struct Bounds {
    var left = Int.max, top = Int.max, right = 0, bottom = 0
    var width: Int { right - left }
    var height: Int { bottom - top }
    mutating func add(_ x: Int, _ y: Int) {
        left = min(left, x)
        top = min(top, y)
        right = max(right, x + 1)
        bottom = max(bottom, y + 1)
    }
    func insets(_ n: Int) -> [Int] { [left, top, n-right, n-bottom] }
}

// Choose the real point-size representation at the requested backing scale.
// A 128 pt @2x icon and a 256 pt @1x icon can have different optical margins.
func pixels(_ image: NSImage, _ points: Int, _ scale: Int) -> [UInt8] {
    let n = points * scale
    var rgba = [UInt8](repeating: 0, count: n*n*4)
    rgba.withUnsafeMutableBytes { data in
        guard let cg = CGContext(data: data.baseAddress, width: n, height: n, bitsPerComponent: 8,
                                 bytesPerRow: n*4, space: CGColorSpace(name: CGColorSpace.sRGB)!,
                                 bitmapInfo: CGImageAlphaInfo.premultipliedLast.rawValue) else {
            fail("cannot allocate the \(n) px bitmap")
        }
        cg.scaleBy(x: CGFloat(scale), y: CGFloat(scale))
        image.size = NSSize(width: points, height: points)
        let frame = CGRect(origin: .zero, size: image.size)
        var proposed = frame
        let context = NSGraphicsContext(cgContext: cg, flipped: false)
        guard let icon = image.cgImage(forProposedRect: &proposed, context: context, hints: nil) else {
            fail("no \(points) pt @\(scale)x representation")
        }
        cg.draw(icon, in: frame)
    }
    return rgba
}

struct Shell {
    var body = Bounds(), visible = Bounds()
    let alpha: [UInt8], coverage: [UInt8]
    let solid: Bool

    // Flood only from the canvas perimeter. Enclosed holes in artwork do not
    // change the external contour. Preserve transparent padding and soft shadow.
    init(_ rgba: [UInt8], _ n: Int) {
        var outer = [UInt8](repeating: 255, count: n*n)
        var queue = [Int]()
        func visit(_ i: Int) {
            if outer[i] == 255 && rgba[4*i+3] < 255 {
                outer[i] = rgba[4*i+3]
                queue.append(i)
            }
        }
        for i in 0..<n {
            visit(i)
            visit((n-1)*n+i)
            visit(i*n)
            visit(i*n+n-1)
        }
        while let i = queue.popLast() {
            if i%n > 0 { visit(i-1) }
            if i%n < n-1 { visit(i+1) }
            if i >= n { visit(i-n) }
            if i+n < n*n { visit(i+n) }
        }
        var filled = 0, painted = 0
        var mask = [UInt8](repeating: 0, count: n*n)
        for i in outer.indices where outer[i] > 0 {
            visible.add(i%n, i/n)
            mask[i] = 1
            if outer[i] > 128 {
                mask[i] = 2
                body.add(i%n, i/n)
                filled += 1
                if rgba[4*i+3] > 128 { painted += 1 }
            }
        }
        alpha = outer
        coverage = mask
        // Hollow or generic icons cannot define the baseline, even after filling holes.
        solid = filled > n*n/2 && filled < n*n*9/10 && painted*10 >= filled*9
    }
}

// Measure the complete coloured mark, including the symbol. Use the central
// third to exclude sky/water, and the vector's three ink colours with an sRGB
// tolerance for system lighting. Small icons lack enough samples for this test.
func checkMark(_ rgba: [UInt8], _ n: Int, _ tile: Bounds, _ label: String) {
    let inks = [(7,24,92), (0,191,242), (235,0,139)]
    var hits = [0,0,0], bounds = Bounds()
    for y in n/3..<(n-n/3) {
        for x in tile.left..<tile.right {
            let i = (y*n+x)*4
            for (k, rgb) in inks.enumerated() {
                let distance = abs(Int(rgba[i])-rgb.0) + abs(Int(rgba[i+1])-rgb.1) + abs(Int(rgba[i+2])-rgb.2)
                if distance <= 42 {
                    bounds.add(x,y)
                    hits[k] += 1
                    break
                }
            }
        }
    }
    guard hits.allSatisfy({ $0 > n*n/350 }) else {
        fail("\(label) missing KIX colours \(hits). Check the icon macOS returns for this path.")
    }
    let dx = Double(bounds.left + bounds.right - tile.left - tile.right)/2
    let dy = Double(bounds.top + bounds.bottom - tile.top - tile.bottom)/2
    let w = Double(bounds.width), h = Double(bounds.height)
    // KIX.svg viewBox and AppIcon.icon layer scale. Allow edge pixel rounding.
    let aspect = 300.0/93.090333
    let width = Double(tile.width) * 300 * 2.865 / 1024
    print(String(format: "  KIX %dx%d  center Δ(%+.1f,%+.1f) px  aspect %.4f", bounds.width, bounds.height, dx, dy, w/h))
    guard abs(dx) <= 1 && abs(dy) <= 1, abs(w-h*aspect) <= aspect+1, abs(w-width) <= 2 else {
        fail("\(label) KIX mark shifted, scaled or stretched")
    }
}

// Compare the public illustration inside the system mask. Ignore the
// bevel and outer shadow, which differ across macOS appearances.
func checkBay(_ rgba: [UInt8], _ n: Int, _ tile: Bounds, _ label: String, _ art: NSImage) {
    let w = tile.width
    guard w == tile.height, w >= 30 else { fail("\(label) expected a square icon") }
    let expected = pixels(art,w,1)
    // Compare block averages so small clouds and runway lines survive
    // resampling at a different backing scale without requiring pixel alignment.
    let count = 24, step = w/30, inset = (w-count*step)/2
    var delta = [Int](repeating: 0, count: count*count*3)
    for y in inset..<(inset+count*step) {
        for x in inset..<(inset+count*step) {
            let i = ((y+tile.top)*n + x+tile.left)*4, j = (y*w+x)*4
            let b = ((y-inset)/step*count + (x-inset)/step)*3
            for channel in 0..<3 {
                delta[b+channel] += Int(rgba[i+channel]) - Int(expected[j+channel])
            }
        }
    }
    let mean = Double(delta.map(abs).reduce(0,+)) / Double(delta.count*step*step)
    print(String(format: "  Osaka Bay mean RGB error %.2f/255", mean))
    guard mean <= 8 else { fail("\(label) expected the Osaka Bay illustration") }
}

guard CommandLine.arguments.count == 2 else { fail("usage: swift Tests/Icon.swift path/to/KIX.app") }
let url = URL(fileURLWithPath: CommandLine.arguments[1]).standardizedFileURL
let art = URL(fileURLWithPath: #filePath).deletingLastPathComponent().deletingLastPathComponent()
    .appendingPathComponent("Assets/Source/AppIcon.icon/Assets")
let hasMark = FileManager.default.fileExists(atPath: art.appendingPathComponent("KIX.svg").path)
guard let bay = NSImage(contentsOf: art.appendingPathComponent("OsakaBay.png")) else {
    fail("missing source illustration")
}
guard let bundle = Bundle(url: url), bundle.infoDictionary?["CFBundleIconName"] as? String == "AppIcon",
      bundle.infoDictionary?["CFBundleIconFile"] as? String == "AppIcon",
      bundle.url(forResource: "AppIcon", withExtension: "icns") != nil,
      bundle.url(forResource: "Assets", withExtension: "car") != nil else {
    fail("expected an AppIcon bundle with Assets.car and AppIcon.icns at \(url.path)")
}
let names = ["Calculator", "Notes", "Calendar", "Contacts", "Maps", "Weather"]
guard let aqua = NSAppearance(named: .aqua) else { fail("Aqua appearance unavailable") }
aqua.performAsCurrentDrawingAppearance {
    let workspace = NSWorkspace.shared
    let icon = workspace.icon(forFile: url.path)
    let references: [NSImage] = names.compactMap { name in
        let path = "/System/Applications/\(name).app"
        return FileManager.default.fileExists(atPath: path) ? workspace.icon(forFile: path) : nil
    }
    for points in [16, 32, 64, 128, 256, 512] {
        for scale in 1...2 {
            let n = points*scale, label = "\(points) pt @\(scale)x"
            let controls = references.map { Shell(pixels($0,points,scale),n) }.filter(\.solid)
            let groups = Dictionary(grouping: controls, by: \.coverage)
            guard let votes = groups.values.max(by: { $0.count < $1.count }),
                  votes.count >= 3, votes.count*2 > controls.count else {
                fail("\(label) no majority among solid macOS reference icons")
            }
            let rgba = pixels(icon,points,scale)
            let actual = Shell(rgba,n), expected = votes[0]
            // Two installs of identical assets can differ by one 8-bit alpha
            // step at antialiased pixels. Require exact body and clear masks.
            var delta = 0, maxAlpha = 0, differing = 0
            for i in actual.alpha.indices where actual.alpha[i] != expected.alpha[i] {
                if actual.coverage[i] != expected.coverage[i] { delta += 1 }
                maxAlpha = max(maxAlpha, abs(Int(actual.alpha[i])-Int(expected.alpha[i])))
                differing += 1
            }
            print("\(label)  refs=\(votes.count)  mask Δ=\(delta) px  alpha Δ=\(differing) px max=\(maxAlpha)/255  body LTRB=\(actual.body.insets(n))  clear LTRB=\(actual.visible.insets(n))")
            guard delta == 0, maxAlpha <= 1 else {
                fail("\(label) expected body LTRB \(expected.body.insets(n)), clear \(expected.visible.insets(n))")
            }
            if n >= 256 {
                if hasMark { checkMark(rgba,n,actual.body,label) }
                else { checkBay(rgba,n,actual.body,label,bay) }
            }
        }
    }
}
print("PASS \(url.path)")
