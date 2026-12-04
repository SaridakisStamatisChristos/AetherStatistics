# Optional independent base-R oracle. No R code is shipped in the runtime package.
# Execute: Rscript --vanilla tests/reference/oracle.R evidence/runs/r-oracle.csv
args <- commandArgs(trailingOnly=TRUE)
out <- if(length(args)) args[1] else 'evidence/runs/r-oracle.csv'
a <- c(1,2,3); b <- c(2,4,6)
fit <- lm(c(1,3,2,4) ~ c(0,1,2,3))
result <- data.frame(
  fixture=c('R05_p','R06_p','R07_p','R08_fisher_p','R09_p','R11_intercept','R11_slope','R02_sf8'),
  value=c(t.test(a,b)$p.value,t.test(c(1,2,3))$p.value,binom.test(8,10)$p.value,
          fisher.test(matrix(c(10,20,20,10),2))$p.value,
          summary(aov(c(0,1,2,2,3,4)~factor(c('A','A','A','B','B','B'))))[[1]][1,'Pr(>F)'],
          coef(fit)[1],coef(fit)[2],pnorm(8,lower.tail=FALSE)),
  oracle=R.version.string)
write.csv(result,out,row.names=FALSE)
