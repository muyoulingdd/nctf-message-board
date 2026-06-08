<?php
session_start();
if(!isset($_SESSION['state'])){
echo "<script>alert('请先登陆！');window.location = './index.php'</script>";
exit();
}else{
if($_SESSION['state']!="已登录"){
echo "<script>alert('请先登陆！');window.location = './index.php'</script>";
exit();
}
}
?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
<title>Xlcteam留言板系统后台</title>
</head>

<body>
<center>
    <h1>恭喜(24001450216周志恒),已拿下后台，离成功只差一步了flag1:nctf{}</h1>
  <p>&nbsp;</p>
  <hr />
  <h3>能来到这里，相信也不是只会用工具的脚本小子了</h3>
  <h3>现在离成功只差一步了</h3>
  <hr />
  <h3>因为程序猿连后台都懒得开发了，为了方便管理，他邪恶地放了一个一句话木马在网站的根目录下<br />
    小马的文件名为：xlcteam.php
	<?php /*
	include './../config.php';
	$con = mysql_connect($db_address,$db_user,$db_pass) or die("不能连接到数据库！！".mysql_error());
    mysql_select_db($db_name,$con);
    mysql_query("set names gb2312");
	$file=mysql_query("SELECT * FROM filename where id=3");
    $filename=mysql_fetch_array($file);
	echo $filename['name'];*/
	?>
	 </h3>
	<hr />
	<h4>哎哟~不错哦
    </h4>
</center>
</body>
</html>
