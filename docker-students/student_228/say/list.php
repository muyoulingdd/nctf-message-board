<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
<?php
session_start();
if(!isset($_SESSION['state']) || $_SESSION['state']!='已登录'){
echo '管理员来的地方你来干嘛？！';
exit();
}
$control=$_GET['con'];
$id=$_GET['id'];
$id=intval($id);
if($control!=""){
include 'config.php';

$con = mysql_connect($db_address,$db_user,$db_pass) or die("不能连接到数据库！！".mysql_error());
mysql_select_db($db_name,$con);
mysql_query("set names gb2312");
if($control=="1"){
mysql_query("UPDATE message SET display = 1 WHERE id = $id");
}else{
mysql_query("UPDATE message SET display = 0 WHERE id = $id");
}
mysql_close($con);
}
?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
<title>留言审核</title>
</head>

<body>
<center>
  <h1>留言管理</h1>
  <div id="msg" name="msg" align="left" style="width:1024px">
  <h2>客户留言：    </h2><hr /><br />
  <?php
	//这里输出用户留言 
	include 'antixss.php';
	include 'config.php';
	$con = mysql_connect($db_address,$db_user,$db_pass) or die("不能连接到数据库！！".mysql_error());
    mysql_select_db($db_name,$con);
	$page=$_GET['page'];
	if($page=="" || $page==0){
	 $page='1';
	 }
	$page=intval($page);
	$start=($page-1)*7;
	$last=$page*7;
	$result=mysql_query("SELECT * FROM `liuyanban` ORDER BY id LIMIT $start,$last");
	if(mysql_num_rows($result)>0){
	while($rs=mysql_fetch_array($result)){
	echo htmlspecialchars($rs['nice']).":<br />";
	echo '&nbsp;&nbsp;&nbsp;&nbsp;'.antixss($rs['say']).'<br /><br />';
	if($rs['display']==0){
	echo '<center><a href="./list.php?con=1&id='.$rs['id'].'">显示</a></center><hr />';
	}else{
	echo '<center><a href="./list.php?con=0&id='.$rs['id'].'">屏蔽</a></center><hr />';
	}
	}
	}
	mysql_free_result($result);
	?>
	<center>
	
	  <p><a href="./list.php">首页</a>
        <?php
	$contents=mysql_query("SELECT * FROM `liuyanban`");
	if(mysql_num_rows($contents)>0){
	$num=mysql_num_rows($contents);
	if($num%8!=0){
	$pagenum=intval($num/8)+1;
	}else{
	$pagenum=intval($num/8);
	}
	for($i=1;$i<=$pagenum;$i++){
	echo '<a href="list.php?page='.htmlspecialchars($i).'">'.htmlspecialchars($i).'</a>&nbsp;';
	}
	}
	mysql_free_result($contents);
	mysql_close($con);
	?>
	        <a href="list.php?page=<?php echo htmlspecialchars($pagenum);?>">尾页</a>
	 </p>
	 </center>
  </div>
</center>
</body>
</html>
