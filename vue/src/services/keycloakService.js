import axios from 'axios';

var USER_INFO = null;

export const fetchUserInfoFromBackend = () => {
   return axios.get('/api/userinfo', { withCredentials: true });
};

export async function fetchUserInfo() {
    if (!USER_INFO) {
      console.debug('Fetching user info from backend...');
      const res = await fetchUserInfoFromBackend();
      USER_INFO = res.data;
    }
    return USER_INFO;
};
