
<?php
if(!isset($_COOKIE['username'])){
setcookie('username','');
setcookie('userpass','');
}
?>
<!DOCTYPE html PUBLIC "-//W3C//DTD XHTML 1.0 Transitional//EN" "http://www.w3.org/TR/xhtml1/DTD/xhtml1-transitional.dtd">
<html xmlns="http://www.w3.org/1999/xhtml">
<head>
<meta http-equiv="Content-Type" content="text/html; charset=utf-8" />
<title>皇家邮电渗透测试平台</title>
<style type="text/css">
<!--
.STYLE1 {font-size: 18px}
-->
</style>
</head>

<body>
<center>
  <h1>大连东软信息学院网络工程实训留言板</h1>
  <p><hr />&nbsp;</p>
  <div align="left" style="width:1024px">
    <h3>&nbsp;&nbsp;欢迎来到大连东软信息学院-网络工程客户留言板，各位朋友可以在这里留下对本公司的意见或建议。<br /><br />
        &nbsp;&nbsp;本组织主要为企业提供网络安全服务。正如公司名所说，本公司专注于网络安全事业,同时提供各种网络安全服务，不仅限于网络云维，还可以带领大家在云计算平台遨游，一直俯视竞争对手，从未被黑。<br />
      &nbsp;&nbsp;本公司的经营理念为“安全漏洞早发现，平时作业及时交，竞赛题常常练，考核认真做，期末得分节节高~”。<br />
        &nbsp;&nbsp;你别说别人不如你，iwebsec看谁先通关~ come on！！ </h3>
		 &nbsp;</div>
	<hr />
  <div id="msg" name="msg" align="left" style="width:1024px">
    <h2>客户留言：    </h2><hr /><br />
	<?php
	//这里输出用户留言 
	include 'antixss.php';
$PIKA_ROOT_DIR =  "";
include_once $PIKA_ROOT_DIR."inc/config.inc.php";
include_once $PIKA_ROOT_DIR."inc/function.php";
include_once $PIKA_ROOT_DIR."inc/mysql.inc.php";

$link=connect();
	$page=$_GET['page'];
	if($page=="" || $page==0){
	 $page='1';
	 }
	$page=intval($page);
	$start=($page-1)*7;
	$last=$page*7;

  $query="SELECT * FROM `liuyanban` where display=1 ORDER BY id LIMIT $start,$last";
  $result=execute($link, $query);
  
	$num = mysqli_num_rows($result);
	if($num>0){
	while($rs=mysqli_fetch_assoc($result)){
	echo htmlspecialchars($rs['nice'],ENT_QUOTES).":<br />";
	echo '&nbsp;&nbsp;&nbsp;&nbsp;'.antixss($rs['say']).'<br /><hr />';
	}
	}
	?>
	<center>
	
	  <p><a href="index.php">首页</a>
        <?php
        $query="SELECT * FROM `liuyanban` WHERE display=1";
  $contents=execute($link, $query);
	if(mysqli_num_rows($contents)>0){
	$num=mysqli_num_rows($contents);
	if($num%8!=0){
	$pagenum=intval($num/8)+1;
	}else{
	$pagenum=intval($num/8);
	}
	for($i=1;$i<=$pagenum;$i++){
	echo '<a href="index.php?page='.htmlspecialchars($i).'">'.htmlspecialchars($i).'</a>&nbsp;';
	}
	}
	?>
	        <a href="index.php?page=<?php echo htmlspecialchars($pagenum);?>">尾页</a>
	 </p>
	 <form method="post" action="./so.php">
	   留言搜索(输入ID):
	 <input name="soid" type="text" id="soid" />
	 <input type="submit"  value="搜索"/>
	 </form>
    </center>
  </div>
  <hr />
  <div id="say" name="say" align="left" style="width:1024px"> 
  <h2>留言：</h2>
  <form method="post" action="./preview.php">
  <span class="STYLE1">昵称：</span>
  <input name="nice" type="text" id="nice"
  <?php
  //这里是获取昵称的cookie再显示  value=""
  $username=$_COOKIE['username'];
  $username=htmlspecialchars($username,ENT_QUOTES);
  echo ' value="'.$username.'" ';
  ?> />
  </label>
    <p class="STYLE1">内容：<br />
    &nbsp;&nbsp;&nbsp;<textarea style="width:800px;height:100px" name="usersay" id="usersay"></textarea>
    <label>
        <br />
        &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;
        <input onclick="return checkform()" type="submit" name="Submit" style="width:600px;height:50px" value="预览" />
        </label>
      <br />
&nbsp;&nbsp;&nbsp;&nbsp;(可用[a]网址[/a]代替&lt;a href=&quot;网址&quot; &gt;网址&lt;/a&gt;) </p>
    </form>
  </div>
  <div>
    <h4><a href="./about.php?file=sm.txt">本CMS说明</a></h4>
  </div>
  <div align="center">
  鸣谢·网络21201，21202，21203，21204的同学<br />
  </div>
</center>
<script>
function checkform(){
if(say.nice.value=="" || say.usersay.value==""){
alert("昵称或留言内容不能为空");
return false;
}else{
return true;
}
</script>
</body>
</html>
