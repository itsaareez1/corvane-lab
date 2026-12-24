import SwiftUI

let server = "https://app.corvane.example:8443"
let supportKey = "sk-drv-7Qm2vX9cLr4TnB81"

struct Stop: Identifiable {
    let id, name, address, note: String
}

// The lab's iPhone app has no server: it keeps a session and three
// made-up stops, the way version 1.8.0 keeps them.
func signIn() {
    let d = UserDefaults.standard
    d.set("D-9001", forKey: "driver")
    d.set("rt_1f6e0c5b7d9a4e2283b1c0d4e5f60718", forKey: "refresh")
    d.synchronize()
    print("GET \(server)/v1/support/stops?key=\(supportKey.prefix(6))...")
}

let stops = [
    Stop(id: "CVN-2704-32740", name: "Finn Nes",
         address: "42 Gannet Close, Port Halden", note: "Key under the blue pot"),
    Stop(id: "CVN-2704-92221", name: "Bo Sand",
         address: "84 Mill Street, Port Halden", note: "Back door, code 5861"),
    Stop(id: "CVN-2704-98316", name: "Bo Aker",
         address: "43 Kelp Lane, Port Halden", note: "Away until Friday, use shed"),
]

@main
struct DriverApp: App {
    init() { signIn() }
    var body: some Scene {
        WindowGroup {
            NavigationStack {
                List(stops) { s in
                    VStack(alignment: .leading, spacing: 4) {
                        Text(s.id).font(.headline)
                        Text(s.name)
                        Text(s.address)
                        Text(s.note)
                    }
                }.navigationTitle("Today, 3 stops")
            }
        }
    }
}
