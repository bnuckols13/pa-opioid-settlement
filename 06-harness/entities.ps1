# Build entities_derived.csv (unique managing_org + dollars + type heuristic) and for-profit target list.
$ErrorActionPreference='Stop'
$base = Join-Path $HOME 'opioid-checkbook'
$ck = Import-Csv (Join-Path $base 'checkbook.csv')
function N($v){ $x=0.0; [void][double]::TryParse(($v -replace '[\$,]',''),[ref]$x); $x }
foreach($r in $ck){ $r|Add-Member sp([double](N $r.funds_spent)) -Force; $r|Add-Member cm([double](N $r.funds_committed)) -Force }
$govRe='(?i)(county|borough|city of|township|twp|commonwealth|^SCA$|single county|department of|probation|prison|jail|correctional|sheriff|district attorney|police|university|college|school district|intermediate unit|coroner|commissioners)'
$forprofitRe='(?i)(\bLLC\b|\bL\.L\.C|\bInc\b|\bIncorporated\b|\bCorp\b|\bCompany\b|\bLP\b|, ?LLC|media|marketing|images|creative|solutions group)'
$ent = $ck | Group-Object managing_org | ForEach-Object {
  $g=$_.Group; $name=$_.Name
  $sp=($g|Measure-Object sp -Sum).Sum; $cm=($g|Measure-Object cm -Sum).Sum
  $counties = ($g.county | Select-Object -Unique) -join '; '
  $type = if($name -match $forprofitRe -and $name -notmatch '(?i)county|borough|township'){'for-profit/vendor'}
          elseif($name -match $govRe){'government/public'}
          else{'nonprofit?/other'}
  [pscustomobject]@{
    managing_org=$name; programs=$_.Count; funds_spent=[math]::Round($sp); funds_committed=[math]::Round($cm);
    total=[math]::Round($sp+$cm); entity_type=$type; counties=$counties;
    ein=''; for_profit_flag=if($type -eq 'for-profit/vendor'){'Y'}else{''};
    federal_awards_total=''; overlap_flag=''; litigation=''; sam_excluded=''; license_status=''; shell_flags='';
    principals=''; formation_date=''; donor_match=''; approver_link=''
  }
}
$ent | Sort-Object total -Descending | Export-Csv (Join-Path $base 'plays\entities_derived.csv') -NoTypeInformation
"entities: {0} | for-profit/vendor: {1} | government: {2} | other: {3}" -f $ent.Count, ($ent|? entity_type -eq 'for-profit/vendor').Count, ($ent|? entity_type -eq 'government/public').Count, ($ent|? entity_type -eq 'nonprofit?/other').Count
# emit for-profit target list for API batch
$ent | Where-Object {$_.entity_type -eq 'for-profit/vendor'} | Sort-Object total -Descending | ForEach-Object { $_.managing_org } | Set-Content (Join-Path $base 'plays\forprofit_targets.txt')
"`nTop for-profit/vendor targets:"
$ent | Where-Object {$_.entity_type -eq 'for-profit/vendor'} | Sort-Object total -Descending | Select-Object -First 25 @{n='Total';e={'{0:N0}' -f $_.total}},managing_org | Format-Table -Auto | Out-String -Width 120