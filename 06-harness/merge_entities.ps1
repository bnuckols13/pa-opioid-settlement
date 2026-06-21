# Merge Play 2-4 flag columns into the canonical entities.csv -> entities_enriched.csv (non-destructive).
$ErrorActionPreference='Stop'
$base = Join-Path $HOME 'opioid-checkbook'
$can = Import-Csv (Join-Path $base 'entities.csv')               # canonical (other fork): has 990 data
$fed = @{}; Import-Csv -Delimiter "`t" (Join-Path $base 'plays\federal_awards.tsv') | ForEach-Object { $fed[$_.entity]=$_ }
$api = @{}; Import-Csv -Delimiter "`t" (Join-Path $base 'plays\entity_api_results.tsv') | ForEach-Object { $api[$_.entity]=$_ }
function FindKey($org,$keys){ $oo=($org -replace '[^A-Za-z0-9]',''); foreach($k in $keys){ $kk=($k -replace '[^A-Za-z0-9]',''); if($kk -and ($oo -like "*$kk*" -or $kk -like "*$oo*")){return $k} }; return $null }
# principals/formation recovered for the no-990 vendors (ref/forprofit_principals.md)
$prin = @{
 'Reset BC'           = @{p='Kari Nesmith (LPC, Bridgeville)'; f='NPI 2024-12-09 [DOS UNVERIFIED]'; s='POST-SETTLEMENT stand-up; single officer; residential, Beaver Falls'}
 'Kudu Creative'      = @{p='Sarah Clark'; f='~2014 [UNVERIFIED]'; s='ad agency; non-clinical; ~$1M payment'}
 'LUCEO IMAGES'       = @{p='[UNVERIFIED]'; f='~2009, Colorado [UNVERIFIED]'; s='OUT-OF-STATE creative agency, not a PA entity'}
 'Freedom Healthcare' = @{p='Hunter Farmer'; f='clinic since 2009'; s='established clinical provider; NOT a shell'}
 'MVP Recovery'       = @{p='Brian Corson'; f='NPI 2015'; s='Joint Commission accredited; NOT a shell'}
 'Walk It Out'        = @{p='Robert Diaz; Dr. Katherine Lloyd Diaz'; f='[UNVERIFIED]'; s='PO box; coaching only, no clinical treatment'}
 'McNees Strategic'   = @{p='[McNees Wallace & Nurick affiliate]'; f='[UNVERIFIED]'; s='lobbying firm; non-treatment'}
}
$newcols = 'federal_awards_total','overlap_flag','litigation','shell_flags','principals','formation_date','supplantation_note','sam_excluded','license_status','donor_match','approver_link'
$out = foreach($e in $can){
  $o = [ordered]@{}
  foreach($p in $e.PSObject.Properties){ $o[$p.Name]=$p.Value }
  foreach($c in $newcols){ $o[$c]='' }
  $fk=FindKey $e.managing_org $fed.Keys; $ak=FindKey $e.managing_org $api.Keys
  if($fk -and [double]$fed[$fk].total -gt 0){ $o['federal_awards_total']=$fed[$fk].total; $o['overlap_flag']='FEDERAL_AWARD_PRESENT (verify scope/period)' }
  if($ak){ $cl=$api[$ak].courtlistener_hits; if([int]$cl -gt 0){ $o['litigation']="CourtListener:$cl [UNVERIFIED match]" } }
  if($e.category -eq 'no_990_match' -and $e.managing_org -match '(?i)\bLLC\b|\bInc\b|images|creative|media|marketing|solutions group'){ $o['shell_flags']='NO_990 for-profit/vendor' }
  $pk = ($prin.Keys | Where-Object { $e.managing_org -match [regex]::Escape($_) } | Select-Object -First 1)
  if($pk){ $o['principals']=$prin[$pk].p; $o['formation_date']=$prin[$pk].f; if($o['shell_flags']){$o['shell_flags']=$o['shell_flags']+'; '+$prin[$pk].s}else{$o['shell_flags']=$prin[$pk].s} }
  $o['sam_excluded']='[UNVERIFIED: no SAM API key]'
  if($e.managing_org -match '(?i)prime ?care'){
    $o['donor_match']='Y: principals Bavington(Pres)+Haskins(COO) -> Chester Comm. Moskowitz $8,500 & Maxwell $7,000 (2022-23); Bucks Comm. Marseglia/Harvie [per donor agent]'
    $o['approver_link']='Chester County (PrimeCare $2.26M MAT in Chester Co. Prison) -> donations to both Chester commissioners who approve county settlement spending'
    $o['license_status']='[UNVERIFIED: PA DDAP/DOH licensure pending]'
  }
  [pscustomobject]$o
}
$out | Export-Csv (Join-Path $base 'entities_enriched.csv') -NoTypeInformation
"wrote entities_enriched.csv: {0} rows, {1} columns" -f $out.Count, ($out[0].PSObject.Properties.Name.Count)
"  with federal awards: {0}" -f ($out|Where-Object{$_.federal_awards_total}).Count
"  with litigation:     {0}" -f ($out|Where-Object{$_.litigation}).Count
"  with shell/vendor flag: {0}" -f ($out|Where-Object{$_.shell_flags}).Count
"  with principals:     {0}" -f ($out|Where-Object{$_.principals}).Count