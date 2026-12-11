#include <stdio.h>
         int x=7;int
      main(){for(int n=0
  ;n++<8;x=(x&1)*(3*x+1)+(~
x&1)*(x>>1))printf("%d ",x);}

