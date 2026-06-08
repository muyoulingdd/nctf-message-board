<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
<?php
//后台登陆
include_once "../inc/config.inc.php";
include_once "../inc/function.php";
include_once "../inc/mysql.inc.php";
include './../passencode.php';
session_start();
$username=$_POST['username'];
$userpass=$_POST['userpass'];
if($username=="" || $userpass==""){
echo "<script>alert('用户名或密码不能为空！');window.location = './index.php'</script>";
exit();
}

$con=connect();
$username=mysqli_real_escape_string($con,$username);
$userpass=passencode($userpass);

$query="SELECT * FROM admin WHERE username='$username'";
$result=execute($con, $query);
$num = mysqli_num_rows($result);

//知道我写这个存在漏洞的密码验证算法浪费了多少时间么？！ 哭~
if($num<=0){
echo "<script>alert('$num用户名不存在');window.location = './index.php'</script>";
mysql_free_result($result);
mysql_close($con);
exit();
}

while($rs=mysqli_fetch_assoc($result)){
if($rs['username']==$username){
if(strlen($userpass)!=strlen($rs['userpass'])){
$tt = $rs['userpass'];
$t1=strlen($userpass);
$t2=strlen($tt);
echo "<script>alert('密码错误：长度不一致！$t1!=$t2 $userpass:$tt');window.location = './index.php'</script>";
mysql_free_result($result);
mysql_close($con);
exit();
}
}
for($i=0;$i<=strlen($userpass);++$i){
if(strncmp($userpass,$rs['userpass'],$i)!=0){
echo "<script>alert('密码错误：比较第 $i 位错误！');window.location = './index.php'</script>";
break;
}else{
if($i==strlen($userpass)){
$_SESSION['state']="已登录";
setcookie('username','');
setcookie('userpass','');
setcookie('username',"$username",time()+1200,"/");
setcookie('userpass',"$userpass",time()+1200,"/");
echo "<script>window.location = './arlogined.php'</script>";
						
mysql_close($con);
exit();
}
}
}
mysql_free_result($result);
mysql_close($con);
}
?>