# portcheck.ps1: check TCP ports and return objects, not text.
param(
    [Parameter(Mandatory)] [string[]] $ComputerName,
    [int[]] $Port = @(22, 80, 443)
)

foreach ($c in $ComputerName) {
    foreach ($p in $Port) {
        $client = [System.Net.Sockets.TcpClient]::new()
        try {
            $open = $client.ConnectAsync($c, $p).Wait(1000)
        } catch {
            $open = $false
        } finally {
            $client.Dispose()
        }
        [pscustomobject]@{ Host = $c; Port = $p; Open = $open }
    }
}
