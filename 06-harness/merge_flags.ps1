# Merge API results (federal awards, 990/EIN, litigation) into entities_derived.csv -> entities_flagged.csv
$ErrorActionPreference='Stop'
$base = Join-Path $HOME 'opioid-checkbook'
$ent = Import-Csv (Join-Path $base 'plays\entities_derived.csv')
$fed = @{}; Import-Csv -Delimiter "`t" (Join-Path $base 'plays\federal_awards.tsv') | ForEach-Object { $fed[$_.entity]=$_ }
$api = @{}; Import-Csv -Delimiter "`t" (Join-Path $base 'plays\entity_api_results.tsv') | ForEach-Object { $api[$_.entity]=$_ }
# map checkbook org name -> api target name (loose contains match)
function FindKey($org,$keys){ foreach($k in $keys){ $kk=($k -replace '[^A-Za-z0-9]',''); $oo=($org -replace '[^A-Za-z0-9]',''); if($oo -like "*$kk*" -or $kk -like "*$oo*"){return $k} }; return $null }
$fedKeys=$fed.Keys; $apiKeys=$api.Keys
foreach($e in $ent){
  $fk=FindKey $e.managing_org $fedKeys; $ak=FindKey $e.managing_org $apiKeys
  if($fk){ $e.federal_awards_total=$fed[$fk].total; if([double]$fed[$fk].total -gt 0){$e.overlap_flag='FEDERAL_AWARD_PRESENT (verify scope/period)'} }
  if($ak){
    $hits=$api[$ak].propublica_hits; $ein=$api[$ak].propublica_ein; $cl=$api[$ak].courtlistener_hits
    if($ein -ne 'none' -and $ein){ $e.ein=$ein }
    if(($ein -eq 'none' -or -not $ein) -and $e.for_profit_flag -eq 'Y'){ $e.shell_flags='NO_990 (true for-profit; queue PA DOS principals + address)' }
    if([int]$cl -gt 0){ $e.litigation="CourtListener:$cl hits [UNVERIFIED match]" }
  }
}
$ent | Export-Csv (Join-Path $base 'plays\entities_flagged.csv') -NoTypeInformation
"wrote entities_flagged.csv ({0} rows)" -f $ent.Count
"flagged for-profit no-990: {0}" -f ($ent | Where-Object {$_.shell_flags -match 'NO_990'}).Count
"with federal awards: {0}" -f ($ent | Where-Object {[double]($_.federal_awards_total) -gt 0}).Count
$ent | Where-Object {$_.shell_flags -match 'NO_990' -or [double]($_.federal_awards_total) -gt 0 -or $_.litigation} | Sort-Object {[double]$_.total} -Descending | Select-Object @{n='Total';e={'{0:N0}' -f [double]$_.total}},managing_org,ein,@{n='Federal';e={'{0:N0}' -f [double]$_.federal_awards_total}},litigation,shell_flags | Format-Table -Auto -Wrap | Out-String -Width 150